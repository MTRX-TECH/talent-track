"""schema_v2_1_patches

Revision ID: 9f52276958e1
Revises: 59b822743d5e
Create Date: 2026-11-03 16:30:49.856335

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9f52276958e1'
down_revision: Union[str, Sequence[str], None] = '59b822743d5e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. New Tables
    op.create_table('character_relationships',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('story_id', sa.String(length=36), nullable=False),
        sa.Column('character_id_from', sa.String(length=36), nullable=False),
        sa.Column('character_id_to', sa.String(length=36), nullable=False),
        sa.Column('relationship_type', sa.String(length=50), nullable=False),
        sa.Column('description', sa.String(length=500), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['story_id', 'character_id_from'], ['characters.story_id', 'characters.id'], name='fk_rel_from_char', ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['story_id', 'character_id_to'], ['characters.story_id', 'characters.id'], name='fk_rel_to_char', ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['story_id'], ['stories.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('story_id', 'character_id_from', 'character_id_to', name='uq_char_rel')
    )

    op.create_table('publish_metadata',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('episode_variant_id', sa.String(length=36), nullable=False),
        sa.Column('platform', sa.String(length=20), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('tags', sa.Text(), nullable=True),
        sa.Column('caption', sa.Text(), nullable=True),
        sa.Column('privacy_status', sa.String(length=20), nullable=False),
        sa.Column('language', sa.String(length=5), nullable=False),
        sa.Column('scheduled_time', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.CheckConstraint("language IN ('ta', 'en')", name='check_meta_language'),
        sa.CheckConstraint("platform IN ('youtube', 'instagram', 'manual')", name='check_meta_platform'),
        sa.CheckConstraint("privacy_status IN ('public', 'unlisted', 'private')", name='check_meta_privacy'),
        sa.ForeignKeyConstraint(['episode_variant_id'], ['episode_variants.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('episode_variant_id', 'platform', name='uq_variant_platform_meta')
    )

    op.create_table('review_log',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('episode_variant_id', sa.String(length=36), nullable=False),
        sa.Column('stage', sa.String(length=30), nullable=False),
        sa.Column('reviewer', sa.String(length=100), nullable=False),
        sa.Column('decision', sa.String(length=20), nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.CheckConstraint("decision IN ('approved', 'rejected', 'changes_requested')", name='check_review_decision'),
        sa.CheckConstraint("stage IN ('script_review', 'tamil_review', 'english_review', 'render_review')", name='check_review_stage'),
        sa.ForeignKeyConstraint(['episode_variant_id'], ['episode_variants.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id')
    )

    # 2. Alterations with SQLite batch mode
    with op.batch_alter_table('analytics_records', schema=None) as batch_op:
        batch_op.create_unique_constraint('uq_analytics_job_time', ['publishing_job_id', 'recorded_at'])

    with op.batch_alter_table('episodes', schema=None) as batch_op:
        batch_op.create_unique_constraint('uq_episodes_story_id', ['story_id', 'id'])

    with op.batch_alter_table('scenes', schema=None) as batch_op:
        batch_op.create_unique_constraint('uq_scenes_story_id', ['story_id', 'id'])
        batch_op.create_foreign_key('fk_scene_episode_story', 'episodes', ['story_id', 'episode_id'], ['story_id', 'id'], ondelete='RESTRICT')

    with op.batch_alter_table('continuity_ledger', schema=None) as batch_op:
        batch_op.create_foreign_key('fk_ledger_episode_story', 'episodes', ['story_id', 'episode_id'], ['story_id', 'id'], ondelete='RESTRICT')

    with op.batch_alter_table('jobs', schema=None) as batch_op:
        batch_op.create_index('uq_jobs_active', ['job_type', 'entity_id', 'input_hash'], unique=True, sqlite_where=sa.text("status IN ('queued', 'running', 'retrying')"))

    with op.batch_alter_table('plot_threads', schema=None) as batch_op:
        batch_op.create_foreign_key('fk_thread_opened_ep', 'episodes', ['story_id', 'opened_in_episode_id'], ['story_id', 'id'], ondelete='RESTRICT')
        batch_op.create_foreign_key('fk_thread_resolved_ep', 'episodes', ['story_id', 'resolved_in_episode_id'], ['story_id', 'id'], ondelete='SET NULL')

    with op.batch_alter_table('scene_character_layers', schema=None) as batch_op:
        batch_op.create_foreign_key('fk_layer_scene_story', 'scenes', ['story_id', 'scene_id'], ['story_id', 'id'], ondelete='RESTRICT')
        batch_op.create_foreign_key('fk_layer_char_expression_exists', 'character_expressions', ['character_id', 'expression_name'], ['character_id', 'expression_name'], ondelete='RESTRICT')

    with op.batch_alter_table('video_renders', schema=None) as batch_op:
        batch_op.add_column(sa.Column('superseded_at', sa.DateTime(), nullable=True))

    # 3. Triggers for Append-Only Audit Log and Locked Story Bibles
    op.execute("""
    CREATE TRIGGER IF NOT EXISTS audit_no_update 
    BEFORE UPDATE ON publish_audit_log
    BEGIN 
        SELECT RAISE(ABORT, 'publish_audit_log is append-only: updates disallowed'); 
    END;
    """)

    op.execute("""
    CREATE TRIGGER IF NOT EXISTS audit_no_delete 
    BEFORE DELETE ON publish_audit_log
    BEGIN 
        SELECT RAISE(ABORT, 'publish_audit_log is append-only: deletes disallowed'); 
    END;
    """)

    op.execute("""
    CREATE TRIGGER IF NOT EXISTS bible_locked_no_update 
    BEFORE UPDATE ON story_bibles 
    WHEN OLD.is_locked = 1
    BEGIN 
        SELECT RAISE(ABORT, 'Story Bible version is locked and cannot be updated'); 
    END;
    """)


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS bible_locked_no_update;")
    op.execute("DROP TRIGGER IF EXISTS audit_no_delete;")
    op.execute("DROP TRIGGER IF EXISTS audit_no_update;")

    with op.batch_alter_table('video_renders', schema=None) as batch_op:
        batch_op.drop_column('superseded_at')

    with op.batch_alter_table('scene_character_layers', schema=None) as batch_op:
        batch_op.drop_constraint('fk_layer_char_expression_exists', type_='foreignkey')
        batch_op.drop_constraint('fk_layer_scene_story', type_='foreignkey')

    with op.batch_alter_table('plot_threads', schema=None) as batch_op:
        batch_op.drop_constraint('fk_thread_resolved_ep', type_='foreignkey')
        batch_op.drop_constraint('fk_thread_opened_ep', type_='foreignkey')

    with op.batch_alter_table('jobs', schema=None) as batch_op:
        batch_op.drop_index('uq_jobs_active', sqlite_where=sa.text("status IN ('queued', 'running', 'retrying')"))

    with op.batch_alter_table('continuity_ledger', schema=None) as batch_op:
        batch_op.drop_constraint('fk_ledger_episode_story', type_='foreignkey')

    with op.batch_alter_table('scenes', schema=None) as batch_op:
        batch_op.drop_constraint('fk_scene_episode_story', type_='foreignkey')
        batch_op.drop_constraint('uq_scenes_story_id', type_='unique')

    with op.batch_alter_table('episodes', schema=None) as batch_op:
        batch_op.drop_constraint('uq_episodes_story_id', type_='unique')

    with op.batch_alter_table('analytics_records', schema=None) as batch_op:
        batch_op.drop_constraint('uq_analytics_job_time', type_='unique')

    op.drop_table('review_log')
    op.drop_table('publish_metadata')
    op.drop_table('character_relationships')
