"""initial

Revision ID: 0001_initial
Revises: 
Create Date: 2026-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table('channels', sa.Column('id', sa.Integer(), primary_key=True), sa.Column('name', sa.String(255), nullable=False), sa.Column('youtube_channel_id', sa.String(255), nullable=False, unique=True), sa.Column('created_at', sa.DateTime(), nullable=True), sa.Column('updated_at', sa.DateTime(), nullable=True))
    op.create_table('plan_items', sa.Column('id', sa.Integer(), primary_key=True), sa.Column('title', sa.String(255), nullable=False), sa.Column('category', sa.String(50), nullable=False), sa.Column('planned_date', sa.Date(), nullable=False), sa.Column('status', sa.String(50), nullable=True), sa.Column('created_at', sa.DateTime(), nullable=True), sa.Column('updated_at', sa.DateTime(), nullable=True))
    op.create_table('scripts', sa.Column('id', sa.Integer(), primary_key=True), sa.Column('plan_item_id', sa.Integer(), sa.ForeignKey('plan_items.id'), nullable=False), sa.Column('word_count', sa.Integer(), nullable=True), sa.Column('content', sa.Text(), nullable=False), sa.Column('created_at', sa.DateTime(), nullable=True), sa.Column('updated_at', sa.DateTime(), nullable=True))
    op.create_table('assets', sa.Column('id', sa.Integer(), primary_key=True), sa.Column('plan_item_id', sa.Integer(), sa.ForeignKey('plan_items.id'), nullable=False), sa.Column('kind', sa.String(50), nullable=False), sa.Column('path', sa.String(500), nullable=False), sa.Column('metadata_json', sa.JSON(), nullable=True), sa.Column('created_at', sa.DateTime(), nullable=True), sa.Column('updated_at', sa.DateTime(), nullable=True))
    op.create_table('publish_jobs', sa.Column('id', sa.Integer(), primary_key=True), sa.Column('plan_item_id', sa.Integer(), sa.ForeignKey('plan_items.id'), nullable=False), sa.Column('youtube_video_id', sa.String(255), nullable=True), sa.Column('privacy', sa.String(30), nullable=True), sa.Column('status', sa.String(30), nullable=True), sa.Column('created_at', sa.DateTime(), nullable=True), sa.Column('updated_at', sa.DateTime(), nullable=True))
    op.create_table('analytics_daily', sa.Column('id', sa.Integer(), primary_key=True), sa.Column('plan_item_id', sa.Integer(), sa.ForeignKey('plan_items.id'), nullable=False), sa.Column('stat_date', sa.Date(), nullable=False), sa.Column('views', sa.Integer(), nullable=True), sa.Column('impressions', sa.Integer(), nullable=True), sa.Column('ctr', sa.Float(), nullable=True), sa.Column('avg_view_duration', sa.Float(), nullable=True), sa.Column('retention', sa.Float(), nullable=True), sa.Column('created_at', sa.DateTime(), nullable=True), sa.Column('updated_at', sa.DateTime(), nullable=True))
    op.create_table('optimizer_snapshots', sa.Column('id', sa.Integer(), primary_key=True), sa.Column('best_publish_hour', sa.Integer(), nullable=True), sa.Column('best_category', sa.String(50), nullable=True), sa.Column('best_title_style', sa.String(100), nullable=True), sa.Column('payload', sa.JSON(), nullable=True), sa.Column('created_at', sa.DateTime(), nullable=True), sa.Column('updated_at', sa.DateTime(), nullable=True))
    op.create_table('experiments', sa.Column('id', sa.Integer(), primary_key=True), sa.Column('plan_item_id', sa.Integer(), sa.ForeignKey('plan_items.id'), nullable=False), sa.Column('title_variants', sa.JSON(), nullable=True), sa.Column('thumbnail_variants', sa.JSON(), nullable=True), sa.Column('result_summary', sa.JSON(), nullable=True), sa.Column('created_at', sa.DateTime(), nullable=True), sa.Column('updated_at', sa.DateTime(), nullable=True))
    op.create_table('topic_scores', sa.Column('id', sa.Integer(), primary_key=True), sa.Column('topic', sa.String(255), nullable=False, unique=True), sa.Column('category', sa.String(50), nullable=False), sa.Column('score', sa.Float(), nullable=True), sa.Column('created_at', sa.DateTime(), nullable=True), sa.Column('updated_at', sa.DateTime(), nullable=True))
    op.create_table('quota_logs', sa.Column('id', sa.Integer(), primary_key=True), sa.Column('endpoint', sa.String(100), nullable=False), sa.Column('units', sa.Integer(), nullable=False), sa.Column('total_used', sa.Integer(), nullable=False), sa.Column('created_at', sa.DateTime(), nullable=True), sa.Column('updated_at', sa.DateTime(), nullable=True))
    op.create_table('incidents', sa.Column('id', sa.Integer(), primary_key=True), sa.Column('service', sa.String(100), nullable=False), sa.Column('message', sa.Text(), nullable=False), sa.Column('severity', sa.String(20), nullable=True), sa.Column('resolved', sa.Boolean(), nullable=True), sa.Column('created_at', sa.DateTime(), nullable=True), sa.Column('updated_at', sa.DateTime(), nullable=True))


def downgrade() -> None:
    for table in ['incidents','quota_logs','topic_scores','experiments','optimizer_snapshots','analytics_daily','publish_jobs','assets','scripts','plan_items','channels']:
        op.drop_table(table)
