"""create_calendar_events_tables

Revision ID: create_calendar_events
Revises: add_org_id_to_posts
Create Date: 2025-11-10 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision = 'create_calendar_events'
down_revision = 'add_org_id_to_posts'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Drop existing tables if they exist (from partial migration)
    # This handles the case where the migration partially ran
    # Drop the enum type first if it exists
    op.execute("DROP TYPE IF EXISTS eventtype")
    
    # Drop tables using CASCADE to handle dependencies
    op.execute("DROP TABLE IF EXISTS user_calendar_preferences CASCADE")
    op.execute("DROP TABLE IF EXISTS user_event_links CASCADE")
    op.execute("DROP TABLE IF EXISTS event_post_associations CASCADE")
    op.execute("DROP TABLE IF EXISTS calendar_events CASCADE")
    
    # Create calendar_events table
    op.create_table(
        'calendar_events',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('event_date', sa.Date(), nullable=False),
        sa.Column('end_date', sa.Date(), nullable=True),
        sa.Column('country_code', sa.String(length=10), nullable=True),
        sa.Column('region', sa.String(length=100), nullable=True),
        sa.Column('event_type', sa.String(length=50), nullable=False),
        sa.Column('is_recurring', sa.Boolean(), nullable=True),
        sa.Column('recurrence_pattern', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('suggested_hashtags', postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column('suggested_content_themes', postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column('cultural_significance', sa.Text(), nullable=True),
        sa.Column('is_custom', sa.Boolean(), nullable=True),
        sa.Column('created_by_user_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['created_by_user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_calendar_events_id', 'calendar_events', ['id'], unique=False)
    op.create_index('ix_calendar_events_name', 'calendar_events', ['name'], unique=False)
    op.create_index('ix_calendar_events_event_date', 'calendar_events', ['event_date'], unique=False)
    op.create_index('ix_calendar_events_country_code', 'calendar_events', ['country_code'], unique=False)
    op.create_index('ix_calendar_events_event_type', 'calendar_events', ['event_type'], unique=False)
    op.create_index('idx_event_date_type', 'calendar_events', ['event_date', 'event_type'], unique=False)
    op.create_index('idx_country_date', 'calendar_events', ['country_code', 'event_date'], unique=False)

    # Create event_post_associations table
    op.create_table(
        'event_post_associations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('event_id', sa.Integer(), nullable=False),
        sa.Column('post_id', sa.Integer(), nullable=False),
        sa.Column('association_type', sa.String(length=50), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['event_id'], ['calendar_events.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['post_id'], ['posts.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_event_post_associations_id', 'event_post_associations', ['id'], unique=False)

    # Create user_event_links table (junction table for user-event relationships)
    op.create_table(
        'user_event_links',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('event_id', sa.Integer(), nullable=False),
        sa.Column('is_favorite', sa.Boolean(), nullable=True),
        sa.Column('is_hidden', sa.Boolean(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['event_id'], ['calendar_events.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_user_event', 'user_event_links', ['user_id', 'event_id'], unique=True)

    # Create user_calendar_preferences table
    op.create_table(
        'user_calendar_preferences',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('country_codes', postgresql.ARRAY(sa.String()), nullable=False),
        sa.Column('event_types', postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column('auto_create_drafts', sa.Boolean(), nullable=True),
        sa.Column('auto_draft_event_types', postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column('notification_days_before', sa.Integer(), nullable=True),
        sa.Column('enable_notifications', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id')
    )
    op.create_index('ix_user_calendar_preferences_id', 'user_calendar_preferences', ['id'], unique=False)


def downgrade() -> None:
    # Drop indexes
    op.drop_index('ix_user_calendar_preferences_id', table_name='user_calendar_preferences')
    op.drop_index('idx_user_event', table_name='user_event_links')
    op.drop_index('ix_event_post_associations_id', table_name='event_post_associations')
    op.drop_index('idx_country_date', table_name='calendar_events')
    op.drop_index('idx_event_date_type', table_name='calendar_events')
    op.drop_index('ix_calendar_events_event_type', table_name='calendar_events')
    op.drop_index('ix_calendar_events_country_code', table_name='calendar_events')
    op.drop_index('ix_calendar_events_event_date', table_name='calendar_events')
    op.drop_index('ix_calendar_events_name', table_name='calendar_events')
    op.drop_index('ix_calendar_events_id', table_name='calendar_events')
    
    # Drop tables
    op.drop_table('user_calendar_preferences')
    op.drop_table('user_event_links')
    op.drop_table('event_post_associations')
    op.drop_table('calendar_events')

