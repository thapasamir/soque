#!/usr/bin/env python3
"""
Simple script to run the FastAPI application or Celery worker
"""
import argparse
import uvicorn
from app.core.celery_app import celery_app


def run_server(host: str = "0.0.0.0", port: int = 9000, reload: bool = True):
    """Run the FastAPI application server"""
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )


def run_worker(log_level: str = "info", concurrency: int = 4):
    """Run the Celery worker"""
    celery_app.worker_main([
        "worker",
        "--loglevel", log_level,
        "--concurrency", str(concurrency),
        "--pool", "solo",  # Use solo pool for async tasks
    ])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Run Soque application server or Celery worker"
    )
    parser.add_argument(
        "mode",
        choices=["server", "worker"],
        help="Mode to run: 'server' for FastAPI or 'worker' for Celery worker"
    )
    
    # Server options
    parser.add_argument(
        "--host",
        type=str,
        default="0.0.0.0",
        help="Host to bind the server to (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=9000,
        help="Port to bind the server to (default: 9000)"
    )
    parser.add_argument(
        "--no-reload",
        action="store_true",
        help="Disable auto-reload for server"
    )
    
    # Worker options
    parser.add_argument(
        "--log-level",
        type=str,
        default="info",
        choices=["debug", "info", "warning", "error", "critical"],
        help="Log level for worker (default: info)"
    )
    parser.add_argument(
        "--concurrency",
        type=int,
        default=4,
        help="Number of worker processes (default: 4)"
    )
    
    args = parser.parse_args()
    
    if args.mode == "server":
        run_server(
            host=args.host,
            port=args.port,
            reload=not args.no_reload
        )
    elif args.mode == "worker":
        run_worker(
            log_level=args.log_level,
            concurrency=args.concurrency
        )
