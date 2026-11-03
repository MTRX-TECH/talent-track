"""remove_redundant_foreign_keys

Revision ID: 1e991b73c955
Revises: 9f52276958e1
Create Date: 2026-11-03 16:33:00.833712

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '1e991b73c955'
down_revision: Union[str, Sequence[str], None] = '9f52276958e1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()
    conn.execute(sa.text("PRAGMA foreign_keys = OFF;"))

    # 1. scenes
    conn.execute(sa.text("""
        CREATE TABLE scenes_new (
            id VARCHAR(36) NOT NULL, 
            story_id VARCHAR(36) NOT NULL, 
            episode_id VARCHAR(36) NOT NULL, 
            scene_number INTEGER NOT NULL, 
            narration_text_en VARCHAR(1000), 
            narration_text_ta VARCHAR(1000), 
            background_prompt VARCHAR(1000) NOT NULL, 
            background_image_path VARCHAR(500), 
            camera_motion VARCHAR(30) NOT NULL, 
            duration_seconds FLOAT NOT NULL, 
            degraded BOOLEAN NOT NULL, 
            degraded_reason VARCHAR(500), 
            created_at DATETIME NOT NULL, 
            PRIMARY KEY (id), 
            CONSTRAINT check_scene_camera CHECK (camera_motion IN ('zoom_in', 'zoom_out', 'pan_left', 'pan_right', 'static')), 
            CONSTRAINT uq_ep_scene_num UNIQUE (episode_id, scene_number), 
            CONSTRAINT uq_scenes_story_id UNIQUE (story_id, id), 
            CONSTRAINT fk_scene_episode_story FOREIGN KEY(story_id, episode_id) REFERENCES episodes (story_id, id) ON DELETE RESTRICT
        );
    """))
    conn.execute(sa.text("INSERT INTO scenes_new SELECT * FROM scenes;"))
    conn.execute(sa.text("DROP TABLE scenes;"))
    conn.execute(sa.text("ALTER TABLE scenes_new RENAME TO scenes;"))

    # 2. scene_character_layers
    conn.execute(sa.text("""
        CREATE TABLE scene_character_layers_new (
            id VARCHAR(36) NOT NULL, 
            story_id VARCHAR(36) NOT NULL, 
            scene_id VARCHAR(36) NOT NULL, 
            character_id VARCHAR(36) NOT NULL, 
            expression_name VARCHAR(30) NOT NULL, 
            position_x INTEGER NOT NULL, 
            position_y INTEGER NOT NULL, 
            scale FLOAT NOT NULL, 
            z_index INTEGER NOT NULL, 
            PRIMARY KEY (id), 
            CONSTRAINT fk_layer_scene_story FOREIGN KEY(story_id, scene_id) REFERENCES scenes (story_id, id) ON DELETE RESTRICT, 
            CONSTRAINT fk_layer_character_story FOREIGN KEY(story_id, character_id) REFERENCES characters (story_id, id) ON DELETE RESTRICT, 
            CONSTRAINT fk_layer_char_expression_exists FOREIGN KEY(character_id, expression_name) REFERENCES character_expressions (character_id, expression_name) ON DELETE RESTRICT
        );
    """))
    conn.execute(sa.text("INSERT INTO scene_character_layers_new SELECT * FROM scene_character_layers;"))
    conn.execute(sa.text("DROP TABLE scene_character_layers;"))
    conn.execute(sa.text("ALTER TABLE scene_character_layers_new RENAME TO scene_character_layers;"))

    # 3. plot_threads
    conn.execute(sa.text("""
        CREATE TABLE plot_threads_new (
            id VARCHAR(36) NOT NULL, 
            story_id VARCHAR(36) NOT NULL, 
            title VARCHAR(200) NOT NULL, 
            description VARCHAR(1000) NOT NULL, 
            opened_in_episode_id VARCHAR(36) NOT NULL, 
            resolved_in_episode_id VARCHAR(36), 
            status VARCHAR(20) NOT NULL, 
            created_at DATETIME NOT NULL, 
            resolved_at DATETIME, 
            PRIMARY KEY (id), 
            CONSTRAINT check_thread_status CHECK (status IN ('open', 'resolved', 'cliffhanger')), 
            CONSTRAINT fk_thread_opened_ep FOREIGN KEY(story_id, opened_in_episode_id) REFERENCES episodes (story_id, id) ON DELETE RESTRICT, 
            CONSTRAINT fk_thread_resolved_ep FOREIGN KEY(story_id, resolved_in_episode_id) REFERENCES episodes (story_id, id) ON DELETE SET NULL, 
            FOREIGN KEY(story_id) REFERENCES stories (id) ON DELETE RESTRICT
        );
    """))
    conn.execute(sa.text("INSERT INTO plot_threads_new SELECT * FROM plot_threads;"))
    conn.execute(sa.text("DROP TABLE plot_threads;"))
    conn.execute(sa.text("ALTER TABLE plot_threads_new RENAME TO plot_threads;"))

    # 4. continuity_ledger
    conn.execute(sa.text("""
        CREATE TABLE continuity_ledger_new (
            id VARCHAR(36) NOT NULL, 
            episode_id VARCHAR(36) NOT NULL, 
            story_id VARCHAR(36) NOT NULL, 
            canon_state_changes TEXT NOT NULL, 
            signed_off_by VARCHAR(100), 
            signed_off_at DATETIME, 
            PRIMARY KEY (id), 
            CONSTRAINT fk_ledger_episode_story FOREIGN KEY(story_id, episode_id) REFERENCES episodes (story_id, id) ON DELETE RESTRICT, 
            UNIQUE (episode_id), 
            FOREIGN KEY(story_id) REFERENCES stories (id) ON DELETE RESTRICT
        );
    """))
    conn.execute(sa.text("INSERT INTO continuity_ledger_new SELECT * FROM continuity_ledger;"))
    conn.execute(sa.text("DROP TABLE continuity_ledger;"))
    conn.execute(sa.text("ALTER TABLE continuity_ledger_new RENAME TO continuity_ledger;"))

    conn.execute(sa.text("PRAGMA foreign_keys = ON;"))


def downgrade() -> None:
    pass
