"""SQLAlchemy database models package."""
from app.core.database import Base
from app.models.users import User, RoleEnum
from app.models.otp import OtpToken
from app.models.authorities import Authority
from app.models.categories import ReportCategory
from app.models.reports import Report, ReportStatusEnum, PriorityEnum, CompatiblePoint
from app.models.history import ReportStatusHistory
from app.models.upvotes import ReportUpvote
from app.models.notifications import Notification, NotificationTypeEnum
from app.models.analytics import AnalyticsSnapshot

__all__ = [
    "Base",
    "User",
    "RoleEnum",
    "OtpToken",
    "Authority",
    "ReportCategory",
    "Report",
    "ReportStatusEnum",
    "PriorityEnum",
    "CompatiblePoint",
    "ReportStatusHistory",
    "ReportUpvote",
    "Notification",
    "NotificationTypeEnum",
    "AnalyticsSnapshot",
]
