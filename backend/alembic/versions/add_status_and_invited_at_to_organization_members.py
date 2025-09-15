"""add_status_and_invited_at_to_organization_members

Revision ID: add_status_invited_at
Revises: 1762241017
Create Date: 2025-11-05 22:30:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'add_status_invited_at'
down_revision = '1762241017'  # Points to latest migration head
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add status column
    op.add_column('organization_members', 
        sa.Column('status', sa.String(length=50), nullable=False, server_default='pending')
    )
    
    # Add invited_at column
    op.add_column('organization_members',
        sa.Column('invited_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True)
    )
    
    # Add unique constraint on (user_id, organization_id)
    op.create_unique_constraint(
        'unique_user_organization',
        'organization_members',
        ['user_id', 'organization_id']
    )


def downgrade() -> None:
    # Remove unique constraint
    op.drop_constraint('unique_user_organization', 'organization_members', type_='unique')
    
    # Remove columns
    op.drop_column('organization_members', 'invited_at')
    op.drop_column('organization_members', 'status')

