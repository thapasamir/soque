"""
Multi-repository transaction pattern

This module provides transaction management utilities for coordinating
operations across multiple repositories while maintaining data consistency.
"""
from typing import Optional, TypeVar, Callable, Any
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
import logging

logger = logging.getLogger(__name__)

T = TypeVar('T')


class TransactionManager:
    """
    Transaction manager for coordinating multiple repository operations.
    
    This class provides a simple interface for managing database transactions
    across multiple repositories, ensuring all operations succeed or fail together.
    """
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self._is_committed = False
        self._is_rolled_back = False
    
    async def commit(self) -> None:
        """Commit the current transaction."""
        if not self._is_rolled_back:
            await self.db.commit()
            self._is_committed = True
            logger.debug("Transaction committed successfully")
    
    async def rollback(self) -> None:
        """Rollback the current transaction."""
        if not self._is_committed:
            await self.db.rollback()
            self._is_rolled_back = True
            logger.debug("Transaction rolled back")
    
    async def flush(self) -> None:
        """Flush pending changes without committing."""
        await self.db.flush()
    
    @property
    def session(self) -> AsyncSession:
        """Get the underlying database session."""
        return self.db


@asynccontextmanager
async def transaction(db: AsyncSession):
    """
    Context manager for managing database transactions.
    
    Automatically commits on success and rolls back on exception.
    
    Usage:
        async with transaction(db) as session:
            user = await user_repo.create(session, user_data)
            await org_repo.create(session, org_data)
    
    Args:
        db: The database session to use for the transaction
        
    Yields:
        AsyncSession: The database session to use for operations
    """
    try:
        yield db
        await db.commit()
        logger.debug("Transaction committed successfully")
    except Exception as e:
        await db.rollback()
        logger.error(f"Transaction rolled back due to error: {str(e)}")
        raise


@asynccontextmanager
async def multi_repo_transaction(db: AsyncSession):
    """
    Multi-repository transaction context manager.
    
    Provides a TransactionManager that can be passed to multiple repositories
    to coordinate operations within a single transaction.
    
    Usage:
        async with multi_repo_transaction(db) as tx_manager:
            user = await user_repo.create(tx_manager.session, user_data)
            await org_repo.create(tx_manager.session, org_data)
    
    Args:
        db: The database session to use for the transaction
        
    Yields:
        TransactionManager: Transaction manager with session access
    """
    tx_manager = TransactionManager(db)
    try:
        yield tx_manager
        await tx_manager.commit()
    except Exception as e:
        await tx_manager.rollback()
        logger.error(f"Multi-repository transaction failed: {str(e)}")
        raise


async def with_transaction(
    db: AsyncSession,
    func: Callable[..., Any],
    *args: Any,
    **kwargs: Any
) -> T:
    """
    Execute a function within a transaction context.
    
    Usage:
        result = await with_transaction(
            db, 
            my_service_method,
            param1,
            param2=value
        )
    
    Args:
        db: The database session
        func: The async function to execute
        *args: Positional arguments to pass to the function
        **kwargs: Keyword arguments to pass to the function
        
    Returns:
        The return value of the function
    """
    try:
        result = await func(*args, **kwargs)
        await db.commit()
        return result
    except Exception as e:
        await db.rollback()
        logger.error(f"Transaction failed in with_transaction: {str(e)}")
        raise
