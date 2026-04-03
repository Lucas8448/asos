"""Initial schema — all 14 ASOS entity tables.

Revision ID: 0001
Revises:
Create Date: 2026-04-03
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "missions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="draft"),
        sa.Column("seed", sa.Integer, nullable=False, server_default="42"),
        sa.Column("created_at", sa.DateTime, nullable=True),
        sa.Column("updated_at", sa.DateTime, nullable=True),
    )

    op.create_table(
        "objectives",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("mission_id", sa.String(36), sa.ForeignKey("missions.id"), nullable=False),
        sa.Column("type", sa.String(50), nullable=False),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column("region_geojson", sa.Text, nullable=True),
        sa.Column("priority", sa.Integer, nullable=False, server_default="1"),
        sa.Column("status", sa.String(20), nullable=False, server_default="pending"),
    )

    op.create_table(
        "constraints",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("mission_id", sa.String(36), sa.ForeignKey("missions.id"), nullable=False),
        sa.Column("type", sa.String(50), nullable=False),
        sa.Column("params_json", sa.Text, nullable=False, server_default="{}"),
        sa.Column("is_hard", sa.Boolean, nullable=False, server_default=sa.text("1")),
    )

    op.create_table(
        "phases",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("mission_id", sa.String(36), sa.ForeignKey("missions.id"), nullable=False),
        sa.Column("sequence", sa.Integer, nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="pending"),
        sa.Column("started_at", sa.DateTime, nullable=True),
        sa.Column("ended_at", sa.DateTime, nullable=True),
    )

    op.create_table(
        "teams",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("mission_id", sa.String(36), sa.ForeignKey("missions.id"), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("type", sa.String(20), nullable=False),
        sa.Column("leader_asset_id", sa.String(36), nullable=True),
        sa.Column("status", sa.String(20), nullable=False, server_default="standby"),
    )

    op.create_table(
        "assets",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("asset_class", sa.String(20), nullable=False),
        sa.Column("team_id", sa.String(36), sa.ForeignKey("teams.id"), nullable=True),
        sa.Column("status", sa.String(30), nullable=False, server_default="idle"),
        sa.Column("autonomy_level", sa.Integer, nullable=False, server_default="3"),
        sa.Column("speed", sa.Float, nullable=False, server_default="5.0"),
        sa.Column("range_m", sa.Float, nullable=False, server_default="50000.0"),
        sa.Column("battery_capacity", sa.Float, nullable=False, server_default="1.0"),
    )

    # Add FK from teams.leader_asset_id -> assets.id (deferred because assets created after teams)
    op.create_foreign_key("fk_teams_leader_asset", "teams", "assets", ["leader_asset_id"], ["id"])

    op.create_table(
        "sensors",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("asset_id", sa.String(36), sa.ForeignKey("assets.id"), nullable=False),
        sa.Column("type", sa.String(50), nullable=False),
        sa.Column("range_m", sa.Float, nullable=False, server_default="5000.0"),
        sa.Column("fov_deg", sa.Float, nullable=False, server_default="90.0"),
        sa.Column("detection_probability", sa.Float, nullable=False, server_default="0.8"),
    )

    op.create_table(
        "links",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("from_asset_id", sa.String(36), sa.ForeignKey("assets.id"), nullable=False),
        sa.Column("to_asset_id", sa.String(36), sa.ForeignKey("assets.id"), nullable=False),
        sa.Column("quality", sa.Float, nullable=False, server_default="1.0"),
        sa.Column("latency_ms", sa.Integer, nullable=False, server_default="50"),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.text("1")),
    )

    op.create_table(
        "contacts",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("mission_id", sa.String(36), sa.ForeignKey("missions.id"), nullable=False),
        sa.Column("detected_by_asset_id", sa.String(36), sa.ForeignKey("assets.id"), nullable=False),
        sa.Column("position_x", sa.Float, nullable=False),
        sa.Column("position_y", sa.Float, nullable=False),
        sa.Column("confidence", sa.Float, nullable=False, server_default="0.5"),
        sa.Column("type", sa.String(50), nullable=False, server_default="'unknown'"),
        sa.Column("last_seen_at", sa.DateTime, nullable=True),
    )

    op.create_table(
        "threat_zones",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("mission_id", sa.String(36), sa.ForeignKey("missions.id"), nullable=False),
        sa.Column("type", sa.String(30), nullable=False),
        sa.Column("center_x", sa.Float, nullable=False),
        sa.Column("center_y", sa.Float, nullable=False),
        sa.Column("radius_m", sa.Float, nullable=False),
        sa.Column("intensity", sa.Float, nullable=False, server_default="1.0"),
        sa.Column("active", sa.Boolean, nullable=False, server_default=sa.text("1")),
    )

    op.create_table(
        "events",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("mission_id", sa.String(36), sa.ForeignKey("missions.id"), nullable=False),
        sa.Column("topic", sa.String(50), nullable=False),
        sa.Column("event_type", sa.String(50), nullable=False),
        sa.Column("entity_id", sa.String(36), nullable=False),
        sa.Column("payload_json", sa.Text, nullable=False, server_default="{}"),
        sa.Column("timestamp", sa.DateTime, nullable=False),
    )
    op.create_index("ix_events_mission_timestamp", "events", ["mission_id", "timestamp"])

    op.create_table(
        "assignments",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("asset_id", sa.String(36), sa.ForeignKey("assets.id"), nullable=False),
        sa.Column("team_id", sa.String(36), sa.ForeignKey("teams.id"), nullable=False),
        sa.Column("objective_id", sa.String(36), sa.ForeignKey("objectives.id"), nullable=True),
        sa.Column("task_type", sa.String(50), nullable=False, server_default="'patrol'"),
        sa.Column("status", sa.String(20), nullable=False, server_default="'pending'"),
        sa.Column("assigned_at", sa.DateTime, nullable=True),
    )

    op.create_table(
        "explanations",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("entity_id", sa.String(36), nullable=False),
        sa.Column("entity_type", sa.String(50), nullable=False),
        sa.Column("what", sa.Text, nullable=False),
        sa.Column("why", sa.Text, nullable=False),
        sa.Column("what_changed", sa.Text, nullable=False),
        sa.Column("what_next", sa.Text, nullable=False),
        sa.Column("confidence", sa.Float, nullable=False, server_default="0.9"),
        sa.Column("created_at", sa.DateTime, nullable=True),
    )

    op.create_table(
        "replay_frames",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("mission_id", sa.String(36), sa.ForeignKey("missions.id"), nullable=False),
        sa.Column("tick", sa.Integer, nullable=False),
        sa.Column("state_snapshot_json", sa.Text, nullable=False, server_default="{}"),
        sa.Column("timestamp", sa.DateTime, nullable=False),
    )
    op.create_index("ix_replay_frames_mission_tick", "replay_frames", ["mission_id", "tick"])


def downgrade() -> None:
    op.drop_index("ix_replay_frames_mission_tick", table_name="replay_frames")
    op.drop_table("replay_frames")
    op.drop_table("explanations")
    op.drop_table("assignments")
    op.drop_index("ix_events_mission_timestamp", table_name="events")
    op.drop_table("events")
    op.drop_table("threat_zones")
    op.drop_table("contacts")
    op.drop_table("links")
    op.drop_table("sensors")
    op.drop_foreign_key("fk_teams_leader_asset", "teams")
    op.drop_table("assets")
    op.drop_table("teams")
    op.drop_table("phases")
    op.drop_table("constraints")
    op.drop_table("objectives")
    op.drop_table("missions")
