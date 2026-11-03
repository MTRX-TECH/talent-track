"""review_log_and_oauth_channel_patches

Revision ID: 8c3a644c60d0
Revises: 1e991b73c955
Create Date: 2026-11-03 17:45:13.437894

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '8c3a644c60d0'
down_revision: Union[str, Sequence[str], None] = '1e991b73c955'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Recreate oauth_tokens with id as primary key and uq_platform_account
    op.drop_table('oauth_tokens')
    op.create_table(
        'oauth_tokens',
        sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
        sa.Column('platform', sa.String(length=20), nullable=False),
        sa.Column('account_name', sa.String(length=100), nullable=False, server_default='default'),
        sa.Column('account_id', sa.String(length=100), nullable=False),
        sa.Column('access_token', sa.Text(), nullable=False),
        sa.Column('refresh_token', sa.Text(), nullable=False),
        sa.Column('token_expiry', sa.DateTime(), nullable=False),
        sa.Column('token_type', sa.String(length=20), nullable=False, server_default='Bearer'),
        sa.Column('scopes', sa.String(length=500), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.CheckConstraint("platform IN ('youtube', 'instagram')", name='check_token_platform'),
        sa.UniqueConstraint('platform', 'account_name', name='uq_platform_account')
    )

    with op.batch_alter_table('review_log', schema=None) as batch_op:
        batch_op.add_column(sa.Column('script_hash', sa.String(length=64), nullable=True))
        batch_op.add_column(sa.Column('degraded_override', sa.Boolean(), nullable=False, server_default=sa.text('0')))
        batch_op.add_column(sa.Column('override_reason', sa.String(length=500), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table('review_log', schema=None) as batch_op:
        batch_op.drop_column('override_reason')
        batch_op.drop_column('degraded_override')
        batch_op.drop_column('script_hash')

    op.drop_table('oauth_tokens')
    op.create_table(
        'oauth_tokens',
        sa.Column('platform', sa.String(length=20), primary_key=True, nullable=False),
        sa.Column('account_id', sa.String(length=100), nullable=False),
        sa.Column('access_token', sa.Text(), nullable=False),
        sa.Column('refresh_token', sa.Text(), nullable=False),
        sa.Column('token_expiry', sa.DateTime(), nullable=False),
        sa.Column('token_type', sa.String(length=20), nullable=False, server_default='Bearer'),
        sa.Column('scopes', sa.String(length=500), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.CheckConstraint("platform IN ('youtube', 'instagram')", name='check_token_platform')
    )
