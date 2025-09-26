"""add_organization_id_to_posts

Revision ID: add_org_id_to_posts
Revises: add_status_and_invited_at
Create Date: 2025-11-09 21:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'add_org_id_to_posts'
down_revision = 'add_status_invited_at'  # Points to add_status_and_invited_at migration
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add organization_id column to posts table
    op.add_column('posts', sa.Column('organization_id', sa.Integer(), nullable=True))
    
    # Create foreign key constraint
    op.create_foreign_key(
        'fk_posts_organization_id',
        'posts',
        'organizations',
        ['organization_id'],
        ['id']
    )
    
    # Create index for better query performance
    op.create_index('ix_posts_organization_id', 'posts', ['organization_id'])


def downgrade() -> None:
    # Drop index
    op.drop_index('ix_posts_organization_id', table_name='posts')
    
    # Drop foreign key constraint
    op.drop_constraint('fk_posts_organization_id', 'posts', type_='foreignkey')
    
    # Drop column
    op.drop_column('posts', 'organization_id')

