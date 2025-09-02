from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
import asyncio

from app.core.config import settings

def get_sync_database_url():
    """Get the appropriate database URL for synchronous operations"""
    if settings.DATABASE_URL.startswith("postgresql+asyncpg://"):
        # Convert async PostgreSQL to sync for alembic
        return settings.DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://")
    else:
        return settings.DATABASE_URL

def get_async_database_url():
    """Get the appropriate database URL for async operations"""
    # The DATABASE_URL in config is already set for async operations
    return settings.DATABASE_URL

# Synchronous database setup (for alembic migrations)
engine = create_engine(get_sync_database_url(), echo=settings.DEBUG)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Asynchronous database setup
async_engine = create_async_engine(
    get_async_database_url(),
    echo=settings.DEBUG,
    pool_pre_ping=True,  # Add connection health checks
)
AsyncSessionLocal = sessionmaker(
    async_engine, 
    class_=AsyncSession, 
    expire_on_commit=False,
    autoflush=False,  # Add autoflush=False to prevent premature commits
)

Base = declarative_base()


async def get_async_db():
    """
    Dependency for getting async database session.
    
    This is the primary method for getting database sessions in FastAPI routes.
    The session is automatically closed after the request completes.
    
    Usage:
        @router.get("/users")
        async def get_users(db: AsyncSession = Depends(get_async_db)):
            return await user_repository.find_all(db)
    
    Yields:
        AsyncSession: Database session for use in the request
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


def get_db():
    """
    Dependency for getting synchronous database session.
    
    This is primarily used for migrations and synchronous operations.
    For FastAPI routes, use get_async_db() instead.
    
    Yields:
        Session: Synchronous database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


async def init_db():
    # Import all models to ensure they are registered with SQLAlchemy
    from app.features.user.models.user import User
    from app.features.organization.models.organization import Organization, OrganizationMember
    from app.features.social_account.models.social_account import SocialAccount, SocialPlatform, SocialAccountStatus
    from app.features.posts.models.post import Post, PostStatus, PlatformPostStatus, MediaType
    from app.features.calendar.models.calendar_event import CalendarEvent, EventType, EventPostAssociation, UserEventLink, UserCalendarPreferences

    
    # Auto-sync database schema in development
    if settings.AUTO_SYNC_DB and settings.ENVIRONMENT == "development":
        # Run pending migrations automatically in development
        try:
            from alembic.config import Config
            from alembic import command
            from alembic.runtime.migration import MigrationContext
            from alembic.script import ScriptDirectory
            
            # Check if there are pending migrations
            alembic_cfg = Config("alembic.ini")
            script = ScriptDirectory.from_config(alembic_cfg)
            
            # Get current database revision
            with engine.connect() as connection:
                context = MigrationContext.configure(connection)
                current_rev = context.get_current_revision()
                head_rev = script.get_current_head()
                
                if current_rev != head_rev:
                    print(f"Auto-running migrations: {current_rev} -> {head_rev}")
                    # Run migrations using sync engine
                    command.upgrade(alembic_cfg, "head")
                    print("Migrations completed successfully")
        except Exception as e:
            print(f"Warning: Could not auto-run migrations: {e}")
            print("Falling back to create_all (only creates missing tables, not columns)")
            # Fallback: create missing tables (won't add columns to existing tables)
    async with async_engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all, checkfirst=True)
