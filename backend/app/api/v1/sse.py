"""Server-Sent Events (SSE) endpoints for real-time updates"""
from fastapi import APIRouter, Request, Query, HTTPException
from fastapi.responses import StreamingResponse
from typing import Optional
import asyncio
import logging
import json
import time

from app.core.sse_manager import sse_manager, KEEPALIVE_INTERVAL
from app.core.database import AsyncSessionLocal
from app.features.user.repository.user import UserRepository

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/posts/{post_id}/status")
async def post_status_stream(
    request: Request,
    post_id: int,
    token: Optional[str] = Query(None)
):
    """
    SSE endpoint for real-time post publishing status updates.
    
    Clients connect to this endpoint to receive updates when publishing completes.
    
    Usage:
        GET /api/v1/posts/{post_id}/status?token=<jwt_token>
    
    The connection will remain open and send events when:
    - Post publishing completes
    - Post publishing fails
    - Any status changes occur
    """
    # Authenticate user without creating a long-lived database session
    if not token:
        raise HTTPException(status_code=401, detail="Token required")
    
    try:
        # Verify token without database lookup first
        from app.core.security import verify_token
        user_id_str = verify_token(token)
        if not user_id_str:
            raise HTTPException(status_code=401, detail="Invalid token")
        
        user_id = int(user_id_str)
        
        # Quick database check to verify user exists (short-lived session)
        # Session is automatically closed when exiting the context manager
        async with AsyncSessionLocal() as db:
            user_repo = UserRepository()
            user = await user_repo.find_by_id(db, user_id)
            if not user:
                raise HTTPException(status_code=401, detail="User not found")
        
        logger.debug(f"SSE connection authenticated for user {user_id}, post {post_id}")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to authenticate SSE connection: {e}", exc_info=True)
        raise HTTPException(status_code=401, detail="Authentication failed")
    
    # Create SSE connection
    queue = await sse_manager.connect(user_id, post_id)
    
    async def event_generator():
        """Generate SSE events with proper error handling"""
        last_keepalive = time.time()
        keepalive_interval = 30.0
        
        try:
            # Send initial connection message
            connection_message = {
                "type": "connected",
                "message": "SSE connection established",
                "post_id": post_id,
                "timestamp": time.time()
            }
            yield f"data: {json.dumps(connection_message)}\n\n"
            
            # Keep connection alive and send events
            while True:
                # Check if client disconnected
                if await request.is_disconnected():
                    logger.debug(f"Client disconnected for user {user_id}, post {post_id}")
                    break
                
                try:
                    # Wait for event with timeout to send keepalive
                    timeout = keepalive_interval
                    message = await asyncio.wait_for(queue.get(), timeout=timeout)
                    yield message
                    last_keepalive = time.time()
                    
                except asyncio.TimeoutError:
                    # Send keepalive comment to prevent connection timeout
                    current_time = time.time()
                    if current_time - last_keepalive >= keepalive_interval:
                        yield ": keepalive\n\n"
                        last_keepalive = current_time
                        
                except asyncio.CancelledError:
                    logger.debug(f"SSE connection cancelled for user {user_id}, post {post_id}")
                    break
                    
                except Exception as e:
                    logger.error(
                        f"Error in SSE event generator for user {user_id}, post {post_id}: {e}",
                        exc_info=True
                    )
                    # Send error event to client
                    error_message = {
                        "type": "error",
                        "message": "An error occurred processing events",
                        "timestamp": time.time()
                    }
                    yield f"data: {json.dumps(error_message)}\n\n"
                    break
                    
        except asyncio.CancelledError:
            logger.debug(f"SSE generator cancelled for user {user_id}, post {post_id}")
        except Exception as e:
            logger.error(
                f"SSE connection error for user {user_id}, post {post_id}: {e}",
                exc_info=True
            )
        finally:
            # Clean up connection
            sse_manager.disconnect(user_id, post_id, queue)
            logger.info(
                f"SSE connection closed for user {user_id}, post {post_id}. "
                f"Active connections: {sse_manager.get_connection_count(user_id, post_id)}"
            )
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"  # Disable nginx buffering
        }
    )

