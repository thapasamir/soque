"""Server-Sent Events (SSE) connection manager for real-time updates"""
from typing import Dict, Set, Optional
from fastapi.responses import StreamingResponse
import asyncio
import json
import logging
import time
import redis.asyncio as aioredis
from app.core.config import settings

logger = logging.getLogger(__name__)

# Constants
MAX_QUEUE_SIZE = 100  # Maximum events queued per connection
KEEPALIVE_INTERVAL = 30  # Seconds between keepalive messages


class SSEManager:
    """Manages SSE connections for real-time updates"""
    
    def __init__(self):
        # Map of (user_id, post_id) -> set of connection queues
        self.active_connections: Dict[tuple[int, int], Set[asyncio.Queue]] = {}
        # Lock for thread-safe operations
        self._lock = asyncio.Lock()
    
    async def connect(self, user_id: int, post_id: int) -> asyncio.Queue:
        """
        Create a new SSE connection for a user watching a specific post.
        
        Args:
            user_id: User ID
            post_id: Post ID
            
        Returns:
            Queue that will receive events
        """
        key = (user_id, post_id)
        
        async with self._lock:
            if key not in self.active_connections:
                self.active_connections[key] = set()
            
            # Create bounded queue to prevent memory issues
            queue = asyncio.Queue(maxsize=MAX_QUEUE_SIZE)
            self.active_connections[key].add(queue)
            
            total_connections = len(self.active_connections[key])
            logger.info(
                f"SSE connection added for user {user_id}, post {post_id}. "
                f"Total connections: {total_connections}"
            )
        
        return queue
    
    def disconnect(self, user_id: int, post_id: int, queue: asyncio.Queue) -> None:
        """
        Remove an SSE connection.
        
        Args:
            user_id: User ID
            post_id: Post ID
            queue: Queue to remove
        """
        key = (user_id, post_id)
        
        # Thread-safe removal
        if key in self.active_connections:
            self.active_connections[key].discard(queue)
            
            # Clean up empty sets
            if not self.active_connections[key]:
                del self.active_connections[key]
            
            logger.debug(
                f"SSE connection removed for user {user_id}, post {post_id}"
            )
    
    def get_connection_count(self, user_id: Optional[int] = None, post_id: Optional[int] = None) -> int:
        """
        Get the number of active connections.
        
        Args:
            user_id: Optional user ID to filter by
            post_id: Optional post ID to filter by
            
        Returns:
            Number of active connections
        """
        if user_id is not None and post_id is not None:
            key = (user_id, post_id)
            return len(self.active_connections.get(key, set()))
        
        return sum(len(queues) for queues in self.active_connections.values())
    
    async def send_event(
        self,
        user_id: int,
        post_id: int,
        event_type: str,
        data: dict
    ) -> int:
        """
        Send an SSE event to all connections for a specific user and post.
        
        Args:
            user_id: User ID
            post_id: Post ID
            event_type: Event type (e.g., 'publish_complete', 'publish_failed')
            data: Event data dictionary
            
        Returns:
            Number of connections the event was sent to
        """
        key = (user_id, post_id)
        
        async with self._lock:
            if key not in self.active_connections:
                logger.debug(
                    f"No SSE connections found for user {user_id}, post {post_id}"
                )
                return 0
            
            # Create a copy of the set to iterate over safely
            queues = list(self.active_connections[key])
        
        event = {
            "type": event_type,
            "post_id": post_id,
            "timestamp": time.time(),
            **data
        }
        
        message = f"data: {json.dumps(event)}\n\n"
        
        sent_count = 0
        disconnected = set()
        
        for queue in queues:
            try:
                # Use put_nowait to avoid blocking, handle queue full
                try:
                    queue.put_nowait(message)
                    sent_count += 1
                except asyncio.QueueFull:
                    logger.warning(
                        f"SSE queue full for user {user_id}, post {post_id}. "
                        "Dropping event."
                    )
                    disconnected.add(queue)
            except Exception as e:
                logger.error(
                    f"Error sending SSE event to queue: {e}",
                    exc_info=True
                )
                disconnected.add(queue)
        
        # Remove disconnected queues (thread-safe)
        if disconnected:
            async with self._lock:
                for queue in disconnected:
                    if key in self.active_connections:
                        self.active_connections[key].discard(queue)
        
        return sent_count
    
    async def send_post_update(
        self,
        user_id: int,
        post_id: int,
        status: str,
        data: dict = None
    ) -> None:
        """
        Send a post status update event.
        
        Args:
            user_id: User ID
            post_id: Post ID
            status: Post status ('completed', 'failed', 'publishing')
            data: Additional data (platform_results, errors, etc.)
        """
        event_data = {
            "status": status,
            **(data or {})
        }
        
        await self.send_event(user_id, post_id, "post_update", event_data)


# Global SSE manager instance
sse_manager = SSEManager()


class RedisSubscriber:
    """Redis Pub/Sub subscriber for receiving Celery task updates"""
    
    def __init__(self, redis_url: str):
        self.redis_url = redis_url
        self.redis_client: aioredis.Redis = None
        self.pubsub = None
        self._running = False
    
    async def connect(self):
        """Connect to Redis"""
        self.redis_client = aioredis.from_url(
            self.redis_url,
            decode_responses=True
        )
        self.pubsub = self.redis_client.pubsub()
        logger.info("Redis subscriber connected")
    
    async def subscribe(self, channel_pattern: str):
        """Subscribe to Redis channel pattern"""
        await self.pubsub.psubscribe(channel_pattern)
        logger.info(f"Subscribed to Redis channel pattern: {channel_pattern}")
    
    async def listen(self):
        """Listen for messages and forward to SSE manager"""
        try:
            await self.connect()
            await self.subscribe("post:*:update")
            
            self._running = True
            logger.info("Starting Redis subscriber listener")
            
            async for message in self.pubsub.listen():
                if not self._running:
                    break
                
                if message["type"] == "pmessage":
                    try:
                        # Parse channel name: "post:123:update"
                        channel = message["channel"]
                        parts = channel.split(":")
                        if len(parts) == 3:
                            post_id = int(parts[1])
                            # Parse message data
                            data = json.loads(message["data"])
                            user_id = data.get("user_id")
                            status = data.get("status")
                            event_data = data.get("data", {})
                            
                            # Forward to SSE manager
                            await sse_manager.send_post_update(
                                user_id=user_id,
                                post_id=post_id,
                                status=status,
                                data=event_data
                            )
                            
                            logger.debug(
                                f"Forwarded Redis message to SSE: post {post_id}, "
                                f"user {user_id}, status {status}"
                            )
                    except Exception as e:
                        logger.error(f"Error processing Redis message: {e}", exc_info=True)
                        
        except Exception as e:
            logger.error(f"Error in Redis subscriber: {e}", exc_info=True)
            # Don't disconnect on error, let it reconnect
        except asyncio.CancelledError:
            logger.info("Redis subscriber cancelled")
            await self.disconnect()
            raise
    
    async def disconnect(self):
        """Disconnect from Redis"""
        try:
            if self.pubsub:
                try:
                    await self.pubsub.punsubscribe()
                except Exception:
                    pass
                try:
                    await self.pubsub.close()
                except Exception:
                    pass
        except Exception as e:
            logger.error(f"Error during pubsub disconnect: {e}")
        
        try:
            if self.redis_client:
                await self.redis_client.close()
        except Exception as e:
            logger.error(f"Error closing Redis client: {e}")
        
        self._running = False
        logger.info("Redis subscriber disconnected")


# Global Redis subscriber instance
redis_subscriber = RedisSubscriber(settings.CELERY_BROKER_URL)

