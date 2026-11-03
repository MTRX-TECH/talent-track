"""channel_snapshots_analytics_source_and_queue_hold

Revision ID: 62c912a1a031
Revises: 8c3a644c60d0
Create Date: 2026-11-03 18:25:33.950558

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '62c912a1a031'
down_revision: Union[str, Sequence[str], None] = '8c3a644c60d0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'channel_snapshots',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('platform', sa.String(length=20), nullable=False),
        sa.Column('account_name', sa.String(length=100), nullable=False),
        sa.Column('subscribers_or_followers', sa.Integer(), nullable=False),
        sa.Column('total_lifetime_views', sa.Integer(), nullable=True),
        sa.Column('total_lifetime_posts', sa.Integer(), nullable=True),
        sa.Column('source', sa.String(length=20), nullable=False),
        sa.Column('recorded_at', sa.DateTime(), nullable=False),
        sa.CheckConstraint("platform IN ('youtube', 'instagram')", name='check_channel_platform'),
        sa.CheckConstraint("source IN ('api', 'manual_entry', 'csv_import')", name='check_snapshot_source'),
        sa.CheckConstraint('subscribers_or_followers >= 0', name='check_subs_nonneg'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('platform', 'account_name', 'recorded_at', name='uq_channel_snapshot_time')
    )
    with op.batch_alter_table('analytics_records', schema=None) as batch_op:
        batch_op.add_column(sa.Column('source', sa.String(length=20), nullable=False, server_default=sa.text("'manual_entry'")))

    conn = op.get_bind()
    conn.execute(sa.text("""
        CREATE TABLE publishing_queue_dg_tmp (
            id VARCHAR(36) NOT NULL PRIMARY KEY,
            episode_variant_id VARCHAR(36) NOT NULL,
            video_render_id VARCHAR(36) NOT NULL,
            platform VARCHAR(20) NOT NULL,
            status VARCHAR(20) NOT NULL,
            scheduled_for DATETIME,
            published_at DATETIME,
            external_id VARCHAR(100),
            permalink VARCHAR(500),
            remote_container_id VARCHAR(100),
            attempts INTEGER NOT NULL,
            error_log TEXT,
            hold_reason VARCHAR(500),
            contains_synthetic_media BOOLEAN NOT NULL,
            made_for_kids INTEGER NOT NULL,
            created_at DATETIME NOT NULL,
            CONSTRAINT check_pub_platform CHECK (platform IN ('youtube', 'instagram', 'manual')),
            CONSTRAINT check_pub_status CHECK (status IN ('queued', 'publishing', 'published', 'publish_failed', 'needs_manual', 'held')),
            CONSTRAINT check_made_for_kids_explicit CHECK (made_for_kids IN (0, 1)),
            CONSTRAINT uq_render_platform UNIQUE (video_render_id, platform),
            FOREIGN KEY(episode_variant_id) REFERENCES episode_variants (id) ON DELETE RESTRICT,
            FOREIGN KEY(video_render_id) REFERENCES video_renders (id) ON DELETE RESTRICT
        )
    """))
    conn.execute(sa.text("""
        INSERT INTO publishing_queue_dg_tmp (
            id, episode_variant_id, video_render_id, platform, status,
            scheduled_for, published_at, external_id, permalink,
            remote_container_id, attempts, error_log, hold_reason,
            contains_synthetic_media, made_for_kids, created_at
        )
        SELECT
            id, episode_variant_id, video_render_id, platform, status,
            scheduled_for, published_at, external_id, permalink,
            remote_container_id, attempts, error_log, NULL,
            contains_synthetic_media, made_for_kids, created_at
        FROM publishing_queue
    """))
    conn.execute(sa.text("DROP TABLE publishing_queue"))
    conn.execute(sa.text("ALTER TABLE publishing_queue_dg_tmp RENAME TO publishing_queue"))


def downgrade() -> None:
    conn = op.get_bind()
    conn.execute(sa.text("""
        CREATE TABLE publishing_queue_dg_tmp (
            id VARCHAR(36) NOT NULL PRIMARY KEY,
            episode_variant_id VARCHAR(36) NOT NULL,
            video_render_id VARCHAR(36) NOT NULL,
            platform VARCHAR(20) NOT NULL,
            status VARCHAR(20) NOT NULL,
            scheduled_for DATETIME,
            published_at DATETIME,
            external_id VARCHAR(100),
            permalink VARCHAR(500),
            remote_container_id VARCHAR(100),
            attempts INTEGER NOT NULL,
            error_log TEXT,
            contains_synthetic_media BOOLEAN NOT NULL,
            made_for_kids INTEGER NOT NULL,
            created_at DATETIME NOT NULL,
            CONSTRAINT check_pub_platform CHECK (platform IN ('youtube', 'instagram', 'manual')),
            CONSTRAINT check_pub_status CHECK (status IN ('queued', 'publishing', 'published', 'publish_failed', 'needs_manual')),
            CONSTRAINT check_made_for_kids_explicit CHECK (made_for_kids IN (0, 1)),
            CONSTRAINT uq_render_platform UNIQUE (video_render_id, platform),
            FOREIGN KEY(episode_variant_id) REFERENCES episode_variants (id) ON DELETE RESTRICT,
            FOREIGN KEY(video_render_id) REFERENCES video_renders (id) ON DELETE RESTRICT
        )
    """))
    conn.execute(sa.text("""
        INSERT INTO publishing_queue_dg_tmp (
            id, episode_variant_id, video_render_id, platform, status,
            scheduled_for, published_at, external_id, permalink,
            remote_container_id, attempts, error_log,
            contains_synthetic_media, made_for_kids, created_at
        )
        SELECT
            id, episode_variant_id, video_render_id, platform, status,
            scheduled_for, published_at, external_id, permalink,
            remote_container_id, attempts, error_log,
            contains_synthetic_media, made_for_kids, created_at
        FROM publishing_queue
    """))
    conn.execute(sa.text("DROP TABLE publishing_queue"))
    conn.execute(sa.text("ALTER TABLE publishing_queue_dg_tmp RENAME TO publishing_queue"))

    with op.batch_alter_table('analytics_records', schema=None) as batch_op:
        batch_op.drop_column('source')

    op.drop_table('channel_snapshots')
