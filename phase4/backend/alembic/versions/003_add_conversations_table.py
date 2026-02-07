"""Add conversations table for Phase 3 AI chatbot

Revision ID: 003_phase3_conv
Revises: 002_add_users
Create Date: 2026-01-21

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '003_phase3_conv'
down_revision = '002_add_users'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create conversations table for chat sessions."""
    op.create_table(
        'conversations',
        sa.Column('id', sa.String(), primary_key=True),
        sa.Column('user_id', sa.String(), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('is_archived', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    )
    # Index for user-scoped queries (multi-tenancy performance)
    op.create_index('idx_conversations_user_id', 'conversations', ['user_id'])
    # Index for listing non-archived conversations
    op.create_index('idx_conversations_user_active', 'conversations', ['user_id', 'is_archived'])
    # Index for ordering by most recent activity
    op.create_index('idx_conversations_updated', 'conversations', ['user_id', 'updated_at'])


def downgrade() -> None:
    """Remove conversations table."""
    op.drop_index('idx_conversations_updated')
    op.drop_index('idx_conversations_user_active')
    op.drop_index('idx_conversations_user_id')
    op.drop_table('conversations')
