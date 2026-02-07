"""Initial Task table creation

Revision ID: 001_initial
Revises:
Create Date: 2026-01-09

SP-T085: Initial migration for Task table
Creates the tasks table with all required columns for Phase II Backend API.
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel


# revision identifiers, used by Alembic.
revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create tasks table with all columns from Task model."""
    op.create_table(
        'tasks',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('title', sqlmodel.sql.sqltypes.AutoString(length=500), nullable=False),
        sa.Column('description', sqlmodel.sql.sqltypes.AutoString(length=2000), nullable=True),
        sa.Column('completed', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
    )
    # Create index on user_id for efficient multi-tenant queries
    op.create_index('ix_tasks_user_id', 'tasks', ['user_id'], unique=False)


def downgrade() -> None:
    """Drop tasks table."""
    op.drop_index('ix_tasks_user_id', table_name='tasks')
    op.drop_table('tasks')
