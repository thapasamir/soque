"""add_platform_config_to_platform_posts

Revision ID: add_platform_config
Revises: 35a6f36c209c
Create Date: 2025-01-04 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '1762241017'
down_revision = '35a6f36c209c'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add platform_config JSON column
    op.add_column('platform_posts', sa.Column('platform_config', postgresql.JSON(astext_type=sa.Text()), nullable=True))
    
    # Migrate existing data: populate platform_config from existing fields
    op.execute("""
        UPDATE platform_posts 
        SET platform_config = CASE
            WHEN platform = 'facebook' AND facebook_page_id IS NOT NULL THEN
                jsonb_build_object(
                    'type', 'facebook',
                    'account_id', social_account_id,
                    'page_ids', ARRAY[facebook_page_id]
                )
            WHEN platform = 'instagram' THEN
                jsonb_build_object(
                    'type', 'instagram',
                    'account_id', social_account_id
                )
            ELSE
                jsonb_build_object(
                    'type', platform,
                    'account_id', social_account_id
                )
        END
        WHERE platform_config IS NULL
    """)
    
    # Make platform_config NOT NULL after migration
    op.alter_column('platform_posts', 'platform_config',
                   existing_type=postgresql.JSON(astext_type=sa.Text()),
                   nullable=False)
    
    # Remove facebook_page_id column (data is now in platform_config)
    op.drop_column('platform_posts', 'facebook_page_id')


def downgrade() -> None:
    # Add back facebook_page_id column
    op.add_column('platform_posts', sa.Column('facebook_page_id', sa.String(255), nullable=True))
    
    # Migrate data back: extract facebook_page_id from platform_config
    op.execute("""
        UPDATE platform_posts 
        SET facebook_page_id = CASE
            WHEN platform_config->>'type' = 'facebook' AND jsonb_array_length(platform_config->'page_ids') > 0 THEN
                (platform_config->'page_ids'->>0)
            ELSE NULL
        END
    """)
    
    # Drop platform_config column
    op.drop_column('platform_posts', 'platform_config')

