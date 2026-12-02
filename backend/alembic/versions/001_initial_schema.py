"""Initial database schema with PostGIS and seed data.

Revision ID: 001_initial_schema
Revises: 
Create Date: 2026-11-19 20:50:00.000000

"""
from typing import Sequence, Union
import uuid

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001_initial_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    dialect = bind.dialect.name

    # PostGIS extension if Postgres
    if dialect == 'postgresql':
        op.execute("CREATE EXTENSION IF NOT EXISTS postgis;")

    # 1. users
    op.create_table(
        'users',
        sa.Column('id', sa.UUID(), primary_key=True, default=uuid.uuid4),
        sa.Column('phone', sa.String(length=20), nullable=False, unique=True),
        sa.Column('email', sa.String(length=255), nullable=True, unique=True),
        sa.Column('name_ar', sa.String(length=255), nullable=True),
        sa.Column('name_en', sa.String(length=255), nullable=True),
        sa.Column('role', sa.String(length=50), nullable=False, server_default='citizen'),
        sa.Column('is_verified', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('is_banned', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('ban_reason', sa.Text(), nullable=True),
        sa.Column('avatar_url', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('idx_users_phone', 'users', ['phone'])
    op.create_index('idx_users_role', 'users', ['role'])

    # 2. otp_tokens
    op.create_table(
        'otp_tokens',
        sa.Column('id', sa.UUID(), primary_key=True, default=uuid.uuid4),
        sa.Column('phone', sa.String(length=20), nullable=False),
        sa.Column('code', sa.String(length=6), nullable=False),
        sa.Column('purpose', sa.String(length=50), nullable=False, server_default='login'),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('used', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('idx_otp_phone_used', 'otp_tokens', ['phone', 'used'])

    # 3. authorities
    op.create_table(
        'authorities',
        sa.Column('id', sa.UUID(), primary_key=True, default=uuid.uuid4),
        sa.Column('name_ar', sa.String(length=255), nullable=False),
        sa.Column('name_en', sa.String(length=255), nullable=True),
        sa.Column('category', sa.String(length=100), nullable=False),
        sa.Column('district', sa.String(length=100), nullable=True),
        sa.Column('contact_email', sa.String(length=255), nullable=True),
        sa.Column('sla_hours', sa.Integer(), nullable=False, server_default='72'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('idx_authorities_category', 'authorities', ['category'])

    # 4. report_categories
    op.create_table(
        'report_categories',
        sa.Column('id', sa.UUID(), primary_key=True, default=uuid.uuid4),
        sa.Column('key', sa.String(length=100), nullable=False, unique=True),
        sa.Column('label_ar', sa.String(length=255), nullable=False),
        sa.Column('label_en', sa.String(length=255), nullable=False),
        sa.Column('icon', sa.String(length=100), nullable=True),
        sa.Column('sla_hours', sa.Integer(), nullable=False, server_default='72'),
        sa.Column('priority', sa.Integer(), nullable=False, server_default='5'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.text('true')),
    )
    op.create_index('idx_categories_key', 'report_categories', ['key'])

    # 5. reports
    location_type = sa.String(255)
    if dialect == 'postgresql':
        import geoalchemy2
        location_type = geoalchemy2.Geography(geometry_type='POINT', srid=4326)

    op.create_table(
        'reports',
        sa.Column('id', sa.UUID(), primary_key=True, default=uuid.uuid4),
        sa.Column('report_number', sa.String(length=20), nullable=False, unique=True),
        sa.Column('citizen_id', sa.UUID(), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('category', sa.String(length=100), nullable=True),
        sa.Column('photo_url', sa.Text(), nullable=False),
        sa.Column('photo_thumbnail_url', sa.Text(), nullable=True),
        sa.Column('photo_signature', sa.Text(), nullable=False),
        sa.Column('photo_metadata', sa.JSON(), nullable=True),
        sa.Column('location', location_type, nullable=True),
        sa.Column('lat', sa.Float(), nullable=False),
        sa.Column('lng', sa.Float(), nullable=False),
        sa.Column('address', sa.Text(), nullable=True),
        sa.Column('district', sa.String(length=100), nullable=True),
        sa.Column('ai_category', sa.String(length=100), nullable=True),
        sa.Column('ai_confidence', sa.Float(), nullable=True),
        sa.Column('ai_priority', sa.String(length=20), nullable=True),
        sa.Column('ai_tags', sa.JSON(), nullable=True),
        sa.Column('ai_description_ar', sa.Text(), nullable=True),
        sa.Column('ai_description_en', sa.Text(), nullable=True),
        sa.Column('ai_analysis_raw', sa.JSON(), nullable=True),
        sa.Column('ai_verified', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('needs_human_review', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('status', sa.String(length=50), nullable=False, server_default='submitted'),
        sa.Column('authority_id', sa.UUID(), sa.ForeignKey('authorities.id', ondelete='SET NULL'), nullable=True),
        sa.Column('assigned_to', sa.UUID(), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('duplicate_of', sa.UUID(), sa.ForeignKey('reports.id', ondelete='SET NULL'), nullable=True),
        sa.Column('rejection_reason', sa.Text(), nullable=True),
        sa.Column('sla_deadline', sa.DateTime(timezone=True), nullable=True),
        sa.Column('sla_warning_sent', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('escalated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('escalation_level', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('resolution_note', sa.Text(), nullable=True),
        sa.Column('resolution_photo_url', sa.Text(), nullable=True),
        sa.Column('resolved_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('resolved_by', sa.UUID(), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('upvote_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('view_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('is_public', sa.Boolean(), nullable=False, server_default=sa.text('true')),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('idx_reports_report_number', 'reports', ['report_number'])
    op.create_index('idx_reports_status', 'reports', ['status'])
    op.create_index('idx_reports_citizen', 'reports', ['citizen_id'])
    op.create_index('idx_reports_authority', 'reports', ['authority_id'])
    op.create_index('idx_reports_created', 'reports', ['created_at'])

    # 6. report_status_history
    op.create_table(
        'report_status_history',
        sa.Column('id', sa.UUID(), primary_key=True, default=uuid.uuid4),
        sa.Column('report_id', sa.UUID(), sa.ForeignKey('reports.id', ondelete='CASCADE'), nullable=False),
        sa.Column('old_status', sa.String(length=50), nullable=True),
        sa.Column('new_status', sa.String(length=50), nullable=False),
        sa.Column('changed_by', sa.UUID(), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('note', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('idx_history_report', 'report_status_history', ['report_id'])

    # 7. report_upvotes
    op.create_table(
        'report_upvotes',
        sa.Column('report_id', sa.UUID(), sa.ForeignKey('reports.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('citizen_id', sa.UUID(), sa.ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    # 8. notifications
    op.create_table(
        'notifications',
        sa.Column('id', sa.UUID(), primary_key=True, default=uuid.uuid4),
        sa.Column('user_id', sa.UUID(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('report_id', sa.UUID(), sa.ForeignKey('reports.id', ondelete='SET NULL'), nullable=True),
        sa.Column('type', sa.String(length=50), nullable=False),
        sa.Column('title_ar', sa.Text(), nullable=True),
        sa.Column('title_en', sa.Text(), nullable=True),
        sa.Column('body_ar', sa.Text(), nullable=True),
        sa.Column('body_en', sa.Text(), nullable=True),
        sa.Column('is_read', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('idx_notifications_user', 'notifications', ['user_id', 'is_read'])

    # 9. analytics_snapshots
    op.create_table(
        'analytics_snapshots',
        sa.Column('id', sa.UUID(), primary_key=True, default=uuid.uuid4),
        sa.Column('snapshot_date', sa.Date(), nullable=False),
        sa.Column('district', sa.String(length=100), nullable=True),
        sa.Column('category', sa.String(length=100), nullable=True),
        sa.Column('total_reports', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('resolved_reports', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('escalated_reports', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('avg_resolution_hours', sa.Float(), nullable=True),
        sa.Column('citizen_satisfaction', sa.Float(), nullable=True),
        sa.Column('metrics', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint('snapshot_date', 'district', 'category', name='uq_snapshot_date_district_category'),
    )

    # Seed Report Categories
    categories_table = sa.table(
        'report_categories',
        sa.column('id', sa.UUID),
        sa.column('key', sa.String),
        sa.column('label_ar', sa.String),
        sa.column('label_en', sa.String),
        sa.column('icon', sa.String),
        sa.column('sla_hours', sa.Integer),
        sa.column('priority', sa.Integer),
        sa.column('is_active', sa.Boolean),
    )
    op.bulk_insert(
        categories_table,
        [
            {
                'id': uuid.uuid4(),
                'key': 'water',
                'label_ar': 'تسريبات المياه',
                'label_en': 'Water Leak',
                'icon': '💧',
                'sla_hours': 24,
                'priority': 1,
                'is_active': True,
            },
            {
                'id': uuid.uuid4(),
                'key': 'garbage',
                'label_ar': 'تراكم القمامة',
                'label_en': 'Garbage Accumulation',
                'icon': '🗑️',
                'sla_hours': 48,
                'priority': 2,
                'is_active': True,
            },
            {
                'id': uuid.uuid4(),
                'key': 'road',
                'label_ar': 'تلف الطرق',
                'label_en': 'Road Damage',
                'icon': '🛣️',
                'sla_hours': 72,
                'priority': 3,
                'is_active': True,
            },
            {
                'id': uuid.uuid4(),
                'key': 'lighting',
                'label_ar': 'أعطال الإنارة',
                'label_en': 'Lighting Failure',
                'icon': '💡',
                'sla_hours': 96,
                'priority': 4,
                'is_active': True,
            },
            {
                'id': uuid.uuid4(),
                'key': 'other',
                'label_ar': 'مشكلة أخرى',
                'label_en': 'Other Issue',
                'icon': '📋',
                'sla_hours': 72,
                'priority': 5,
                'is_active': True,
            },
        ],
    )

    # Seed Initial Government Authorities
    authorities_table = sa.table(
        'authorities',
        sa.column('id', sa.UUID),
        sa.column('name_ar', sa.String),
        sa.column('name_en', sa.String),
        sa.column('category', sa.String),
        sa.column('district', sa.String),
        sa.column('contact_email', sa.String),
        sa.column('sla_hours', sa.Integer),
    )
    op.bulk_insert(
        authorities_table,
        [
            {
                'id': uuid.uuid4(),
                'name_ar': 'جهاز نظافة وتجميل مدينة المنيا',
                'name_en': 'El Minya Cleaning Agency',
                'category': 'garbage',
                'district': 'المنيا',
                'contact_email': 'cleaning@elminya.gov.eg',
                'sla_hours': 48,
            },
            {
                'id': uuid.uuid4(),
                'name_ar': 'مديرية الطرق والنقل بالمنيا',
                'name_en': 'Roads & Transport Directorate',
                'category': 'road',
                'district': 'المنيا',
                'contact_email': 'roads@elminya.gov.eg',
                'sla_hours': 72,
            },
            {
                'id': uuid.uuid4(),
                'name_ar': 'شركة توزيع كهرباء مصر الوسطى - قطاع المنيا',
                'name_en': 'Middle Egypt Electricity Company - Minya',
                'category': 'lighting',
                'district': 'المنيا',
                'contact_email': 'electricity@elminya.gov.eg',
                'sla_hours': 96,
            },
            {
                'id': uuid.uuid4(),
                'name_ar': 'شركة مياه الشرب والصرف الصحي بالمنيا',
                'name_en': 'Minya Water & Wastewater Company',
                'category': 'water',
                'district': 'المنيا',
                'contact_email': 'water@elminya.gov.eg',
                'sla_hours': 24,
            },
            {
                'id': uuid.uuid4(),
                'name_ar': 'مجلس مدينة المنيا',
                'name_en': 'El Minya City Council',
                'category': 'other',
                'district': 'المنيا',
                'contact_email': 'council@elminya.gov.eg',
                'sla_hours': 72,
            },
        ],
    )


def downgrade() -> None:
    op.drop_table('analytics_snapshots')
    op.drop_table('notifications')
    op.drop_table('report_upvotes')
    op.drop_table('report_status_history')
    op.drop_table('reports')
    op.drop_table('report_categories')
    op.drop_table('authorities')
    op.drop_table('otp_tokens')
    op.drop_table('users')
