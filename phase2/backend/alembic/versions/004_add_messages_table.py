"""Add messages table for Phase 3 AI chatbot

Revision ID: 004_phase3_msgs
Revises: 003_phase3_conv
Create Date: 2026-01-21

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

# revision identifiers, used by Alembic.
revision = '004_phase3_msgs'
down_revision = '003_phase3_conv'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create messages table for conversation history."""
    op.create_table(
        'messages',
        sa.Column('id', sa.String(), primary_key=True),
        sa.Column('conversation_id', sa.String(), nullable=False),
        sa.Column('role', sa.String(20), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('tool_calls', JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversations.id'], ondelete='CASCADE'),
        sa.CheckConstraint("role IN ('user', 'assistant', 'system')", name='chk_message_role'),
    )
    # Index for loading conversation messages
    op.create_index('idx_messages_conversation_id', 'messages', ['conversation_id'])
    # Index for chronological ordering within conversation
    op.create_index('idx_messages_conversation_created', 'messages', ['conversation_id', 'created_at'])


def downgrade() -> None:
    """Remove messages table."""
    op.drop_index('idx_messages_conversation_created')
    op.drop_index('idx_messages_conversation_id')
    op.drop_table('messages')
