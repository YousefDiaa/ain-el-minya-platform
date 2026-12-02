"""Seed database utility for categories and initial authorities."""
import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.categories import ReportCategory
from app.models.authorities import Authority

DEFAULT_CATEGORIES = [
    {
        "key": "water",
        "label_ar": "تسريبات المياه",
        "label_en": "Water Leak",
        "icon": "💧",
        "sla_hours": 24,
        "priority": 1,
        "is_active": True,
    },
    {
        "key": "garbage",
        "label_ar": "تراكم القمامة",
        "label_en": "Garbage Accumulation",
        "icon": "🗑️",
        "sla_hours": 48,
        "priority": 2,
        "is_active": True,
    },
    {
        "key": "road",
        "label_ar": "تلف الطرق",
        "label_en": "Road Damage",
        "icon": "🛣️",
        "sla_hours": 72,
        "priority": 3,
        "is_active": True,
    },
    {
        "key": "lighting",
        "label_ar": "أعطال الإنارة",
        "label_en": "Lighting Failure",
        "icon": "💡",
        "sla_hours": 96,
        "priority": 4,
        "is_active": True,
    },
    {
        "key": "other",
        "label_ar": "مشكلة أخرى",
        "label_en": "Other Issue",
        "icon": "📋",
        "sla_hours": 72,
        "priority": 5,
        "is_active": True,
    },
]

DEFAULT_AUTHORITIES = [
    {
        "name_ar": "جهاز نظافة وتجميل مدينة المنيا",
        "name_en": "El Minya Cleaning Agency",
        "category": "garbage",
        "district": "المنيا",
        "contact_email": "cleaning@elminya.gov.eg",
        "sla_hours": 48,
    },
    {
        "name_ar": "مديرية الطرق والنقل بالمنيا",
        "name_en": "Roads & Transport Directorate",
        "category": "road",
        "district": "المنيا",
        "contact_email": "roads@elminya.gov.eg",
        "sla_hours": 72,
    },
    {
        "name_ar": "شركة توزيع كهرباء مصر الوسطى - قطاع المنيا",
        "name_en": "Middle Egypt Electricity Company - Minya",
        "category": "lighting",
        "district": "المنيا",
        "contact_email": "electricity@elminya.gov.eg",
        "sla_hours": 96,
    },
    {
        "name_ar": "شركة مياه الشرب والصرف الصحي بالمنيا",
        "name_en": "Minya Water & Wastewater Company",
        "category": "water",
        "district": "المنيا",
        "contact_email": "water@elminya.gov.eg",
        "sla_hours": 24,
    },
    {
        "name_ar": "مجلس مدينة المنيا",
        "name_en": "El Minya City Council",
        "category": "other",
        "district": "المنيا",
        "contact_email": "council@elminya.gov.eg",
        "sla_hours": 72,
    },
]


async def seed_data(session: AsyncSession) -> None:
    """Seed default categories and authorities if not present."""
    # Seed categories
    for cat_data in DEFAULT_CATEGORIES:
        exists = await session.execute(
            select(ReportCategory).where(ReportCategory.key == cat_data["key"])
        )
        if not exists.scalar_one_or_none():
            cat = ReportCategory(id=uuid.uuid4(), **cat_data)
            session.add(cat)

    # Seed authorities
    for auth_data in DEFAULT_AUTHORITIES:
        exists = await session.execute(
            select(Authority).where(Authority.category == auth_data["category"])
        )
        if not exists.scalar_one_or_none():
            auth = Authority(id=uuid.uuid4(), **auth_data)
            session.add(auth)

    # Seed default super_admin for dashboard
    from app.models.users import User, RoleEnum
    admin_exists = await session.execute(
        select(User).where(User.role == RoleEnum.SUPER_ADMIN.value)
    )
    if not admin_exists.scalar_one_or_none():
        admin = User(
            id=uuid.UUID("00000000-0000-0000-0000-000000000001"),
            phone="01000000000",
            email="admin@elminya.gov.eg",
            name_ar="مدير النظام المركزي",
            name_en="Central System Administrator",
            role=RoleEnum.SUPER_ADMIN.value,
            is_verified=True,
            is_banned=False,
        )
        session.add(admin)

    await session.commit()
