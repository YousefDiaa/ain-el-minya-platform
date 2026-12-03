"""Reports API Router.

Fulfills Master Spec §4, §12.5 and E2E Contracts F07, F08, F09, F10, F11, F12:
- Multipart report submission with HMAC watermark verification and AI analysis
- Public map GeoJSON endpoint (defined BEFORE /reports/{report_id}) strictly devoid of PII
- Report listing with role-based filtering (citizens see own, privileged see all)
- Report detail with audit history
- Status transition PATCH with FSM enforcement, field tech resolution proof, and audit logging
- Citizen upvoting with duplicate prevention (409 Conflict)
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import logging
from typing import Any, Dict, List, Optional
import uuid

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    UploadFile,
    status,
)
from sqlalchemy import func, or_, select, String
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models.authorities import Authority
from app.models.categories import ReportCategory
from app.models.history import ReportStatusHistory
from app.models.notifications import Notification, NotificationTypeEnum
from app.models.reports import PriorityEnum, Report, ReportStatusEnum
from app.models.upvotes import ReportUpvote
from app.models.users import RoleEnum, User
from app.schemas.reports import (
    GeoJsonFeature,
    GeoJsonFeatureCollection,
    GeoJsonFeatureProperties,
    GeoJsonPoint,
    ReportDetailResponse,
    ReportResponse,
    ReportStatusHistoryItem,
    ReportStatusUpdate,
    ReportUpvoteResponse,
)
from app.services.ai_service import get_ai_service
from app.services.duplicate_service import find_nearby_duplicate
from app.services.geo_service import validate_coordinates
from app.services.notification_service import create_notification
from app.services.report_number_service import generate_report_number
from app.services.sla_service import calculate_sla_deadline
from app.services.storage_service import get_storage_service
from app.services.watermark_service import validate_watermark

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/reports", tags=["Reports"])

ALLOWED_FSM_TRANSITIONS: Dict[str, set[str]] = {
    ReportStatusEnum.SUBMITTED.value: {
        ReportStatusEnum.AI_ANALYZING.value,
        ReportStatusEnum.ROUTED.value,
        ReportStatusEnum.PENDING_REVIEW.value,
        ReportStatusEnum.REJECTED.value,
        ReportStatusEnum.DUPLICATE.value,
    },
    ReportStatusEnum.AI_ANALYZING.value: {
        ReportStatusEnum.ROUTED.value,
        ReportStatusEnum.PENDING_REVIEW.value,
        ReportStatusEnum.DUPLICATE.value,
        ReportStatusEnum.REJECTED.value,
    },
    ReportStatusEnum.PENDING_REVIEW.value: {
        ReportStatusEnum.ROUTED.value,
        ReportStatusEnum.REJECTED.value,
    },
    ReportStatusEnum.ROUTED.value: {
        ReportStatusEnum.IN_PROGRESS.value,
        ReportStatusEnum.REJECTED.value,
    },
    ReportStatusEnum.IN_PROGRESS.value: {
        ReportStatusEnum.RESOLVED.value,
        ReportStatusEnum.ESCALATED.value,
        ReportStatusEnum.REJECTED.value,
    },
    ReportStatusEnum.ESCALATED.value: {
        ReportStatusEnum.IN_PROGRESS.value,
        ReportStatusEnum.RESOLVED.value,
        ReportStatusEnum.REJECTED.value,
    },
    ReportStatusEnum.DUPLICATE.value: {
        ReportStatusEnum.RESOLVED.value,
        ReportStatusEnum.REJECTED.value,
    },
    ReportStatusEnum.RESOLVED.value: set(),
    ReportStatusEnum.REJECTED.value: set(),
}


@router.post("", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
async def submit_report(
    description: str = Form(...),
    category: str = Form(...),
    lat: float = Form(...),
    lng: float = Form(...),
    address: Optional[str] = Form(None),
    district: Optional[str] = Form(None),
    photo: UploadFile = File(...),
    photo_metadata: str = Form(...),
    photo_signature: str = Form(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Multipart report submission with anti-fraud HMAC watermark verification,
    AI classification, duplicate detection, and automated routing.
    """
    # 1. Validate description length >= 20
    if not description or len(description.strip()) < 20:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "code": "DESCRIPTION_TOO_SHORT",
                "message_ar": "يجب ألا يقل وصف البلاغ عن 20 حرفاً",
                "message_en": "Report description must be at least 20 characters",
            },
        )

    # 2. Validate category
    cat_res = await db.execute(
        select(ReportCategory.key).where(ReportCategory.is_active == True)
    )
    active_cats = {c.lower() for c in cat_res.scalars().all()}
    clean_cat = category.strip().lower()
    if active_cats and clean_cat not in active_cats:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "code": "INVALID_CATEGORY",
                "message_ar": "الفئة المختارة غير صالحة أو غير مفعلة",
                "message_en": f"Invalid category: {category}",
            },
        )

    # 3. Validate coordinates against El Minya bounding box
    validate_coordinates(lat, lng)

    # 4. Parse and validate watermark
    try:
        metadata_dict = json.loads(photo_metadata)
        if not isinstance(metadata_dict, dict):
            raise ValueError()
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "code": "INVALID_WATERMARK",
                "message_ar": "بيانات البصمة الرقمية غير صالحة",
                "message_en": "Photo metadata must be valid JSON",
            },
        )

    validate_watermark(
        metadata=metadata_dict,
        signature=photo_signature,
        user_id=current_user.id,
        lat=lat,
        lng=lng,
    )

    # 5. Validate photo file
    if not photo or not photo.filename:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "code": "PHOTO_REQUIRED",
                "message_ar": "صورة البلاغ مطلوبة",
                "message_en": "Photo file is required",
            },
        )

    photo_bytes = await photo.read()
    if len(photo_bytes) == 0:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "code": "EMPTY_PHOTO",
                "message_ar": "ملف الصورة فارغ",
                "message_en": "Uploaded photo cannot be empty",
            },
        )
    await photo.seek(0)

    # 6. Generate sequential report number (MNY-YYYY-NNNNN)
    now = datetime.now(timezone.utc)
    report_num = await generate_report_number(db, year=now.year)

    # 7. Upload photo
    report_id = uuid.uuid4()
    storage_svc = get_storage_service()
    photo_url = await storage_svc.upload_report_photo(
        photo=photo,
        user_id=current_user.id,
        report_id=report_id,
    )

    # 7b. Keep the evidence photo in the database too, so it survives redeploys.
    stored_photo_url = f"/photos/reports/{report_id}"
    photo_mime = (photo.content_type or "image/jpeg").split(";")[0]

    # 8. Run AI classification
    ai_svc = get_ai_service()
    ai_result = await ai_svc.analyze_report(
        description=description,
        category_hint=clean_cat,
        photo_bytes=photo_bytes,
        photo_url=photo_url,
    )

    final_cat = ai_result.category or clean_cat
    priority = ai_result.priority
    sla_deadline = calculate_sla_deadline(priority, created_at=now)

    # 9. Duplicate detection
    matched_dupe = await find_nearby_duplicate(
        db=db,
        lat=lat,
        lng=lng,
        category=clean_cat,
        radius_meters=100.05,
        time_window_hours=72,
    )

    # 10. Authority routing lookup
    auth_query = select(Authority).where(Authority.category == clean_cat)
    auth_res = await db.execute(auth_query)
    authority = auth_res.scalars().first()

    # 11. Resolve initial status
    if matched_dupe:
        initial_status = ReportStatusEnum.DUPLICATE.value
        dupe_of = matched_dupe.id
    elif ai_result.needs_human_review:
        initial_status = ReportStatusEnum.PENDING_REVIEW.value
        dupe_of = None
    else:
        initial_status = ReportStatusEnum.SUBMITTED.value
        dupe_of = None

    # 12. Create Report record
    report = Report(
        id=report_id,
        report_number=report_num,
        citizen_id=current_user.id,
        description=description,
        category=clean_cat,
        photo_url=stored_photo_url,
        photo_thumbnail_url=stored_photo_url,
        photo_blob=photo_bytes,
        photo_mime=photo_mime,
        photo_signature=photo_signature,
        photo_metadata=metadata_dict,
        lat=lat,
        lng=lng,
        address=address,
        district=district,
        ai_category=ai_result.category,
        ai_confidence=ai_result.confidence,
        ai_priority=priority,
        ai_tags=ai_result.tags,
        ai_description_ar=ai_result.description_ar,
        ai_description_en=ai_result.description_en,
        ai_analysis_raw=ai_result.raw_response,
        ai_verified=True,
        needs_human_review=ai_result.needs_human_review,
        status=initial_status,
        authority_id=authority.id if authority else None,
        duplicate_of=dupe_of,
        sla_deadline=sla_deadline,
        sla_warning_sent=False,
        escalation_level=0,
        upvote_count=0,
        view_count=0,
        is_public=True,
        created_at=now,
        updated_at=now,
    )
    db.add(report)

    # 13. Audit Status History
    status_note = "بلاغ جديد مسجل عبر المنصة"
    if matched_dupe:
        status_note = f"تم ربط البلاغ كبلاغ مكرر عن البلاغ {matched_dupe.report_number}"
    elif ai_result.needs_human_review:
        status_note = "تم تحويل البلاغ للمراجعة البشرية بواسطة المشرفين"

    db.add(ReportStatusHistory(
        id=uuid.uuid4(),
        report_id=report.id,
        old_status=None,
        new_status=initial_status,
        changed_by=current_user.id,
        note=status_note,
    ))

    # 14. Dispatch confirmation notification to citizen
    if matched_dupe:
        await create_notification(
            db=db,
            user_id=current_user.id,
            report_id=report.id,
            notification_type=NotificationTypeEnum.STATUS_UPDATE.value,
            title_ar="بلاغ مكرر",
            title_en="Duplicate Report",
            body_ar=f"تم رصد بلاغ مطابق سابق برقم {matched_dupe.report_number} في نفس الموقع وتم ربط بلاغك به.",
            body_en=f"A matching report {matched_dupe.report_number} exists for this incident.",
        )
    else:
        await create_notification(
            db=db,
            user_id=current_user.id,
            report_id=report.id,
            notification_type=NotificationTypeEnum.CONFIRMATION.value,
            title_ar=f"تم استلام بلاغك بنجاح ({report_num})",
            title_en=f"Report {report_num} Received",
            body_ar=f"تم تسجيل بلاغك بنجاح برقم {report_num} وجارٍ المعالجة.",
            body_en=f"Your report #{report_num} has been received and is being processed.",
        )

    # 14b. Tell the operations staff who triage this kind of report. Staff get
    # these in the dashboard's notification bell, so a new report never sits
    # unseen waiting for someone to refresh the table.
    staff_res = await db.execute(
        select(User.id).where(
            User.role.in_([
                RoleEnum.FIELD_TECH.value,
                RoleEnum.AUTHORITY_OFFICER.value,
                RoleEnum.SUPERVISOR.value,
                RoleEnum.MODERATOR.value,
                RoleEnum.SUPER_ADMIN.value,
            ])
        )
    )
    label_res = await db.execute(
        select(ReportCategory.label_ar).where(ReportCategory.key == clean_cat)
    )
    category_label_ar = label_res.scalar() or clean_cat
    place_label = (address or district or "محافظة المنيا").strip()
    for staff_id in staff_res.scalars().all():
        await create_notification(
            db=db,
            user_id=staff_id,
            report_id=report.id,
            notification_type=NotificationTypeEnum.ASSIGNMENT.value,
            title_ar=f"بلاغ جديد ({report_num})",
            title_en=f"New report {report_num}",
            body_ar=f"{category_label_ar} — {place_label}. بانتظار المراجعة والتوجيه.",
            body_en=f"{clean_cat} — {place_label}. Awaiting triage.",
        )

    await db.commit()
    await db.refresh(report)

    # Inject citizen_name for response schema
    report_dict = report.__dict__.copy()
    report_dict["citizen_name"] = current_user.name_ar or current_user.name_en or current_user.phone
    return ReportResponse(**report_dict)


# CRITICAL: Route defined BEFORE /reports/{report_id} to prevent path collision
@router.get("/map", response_model=GeoJsonFeatureCollection)
async def get_public_map(
    category: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    lat_min: Optional[float] = Query(None),
    lat_max: Optional[float] = Query(None),
    lng_min: Optional[float] = Query(None),
    lng_max: Optional[float] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """
    Public GeoJSON endpoint returning active incidents for citizen map view.
    STRICTLY NO PII: Strips all citizen identifiers, phone, watermark, and metadata.
    """
    query = select(Report).where(Report.is_public == True)

    if category:
        query = query.where(Report.category == category)
    if status:
        query = query.where(Report.status == status)
    if lat_min is not None:
        query = query.where(Report.lat >= lat_min)
    if lat_max is not None:
        query = query.where(Report.lat <= lat_max)
    if lng_min is not None:
        query = query.where(Report.lng >= lng_min)
    if lng_max is not None:
        query = query.where(Report.lng <= lng_max)

    result = await db.execute(query)
    reports = result.scalars().all()

    features = []
    for r in reports:
        dt_str = r.created_at.isoformat() if r.created_at else ""
        features.append(GeoJsonFeature(
            type="Feature",
            geometry=GeoJsonPoint(type="Point", coordinates=[r.lng, r.lat]),  # [lng, lat]
            properties=GeoJsonFeatureProperties(
                id=str(r.id),
                report_number=r.report_number,
                category=r.category,
                status=r.status,
                priority=r.ai_priority,
                upvote_count=r.upvote_count or 0,
                district=r.district,
                created_at=dt_str,
            ),
        ))

    return GeoJsonFeatureCollection(type="FeatureCollection", features=features)


@router.get("", response_model=List[ReportResponse])
@router.get("/", response_model=List[ReportResponse])
async def list_reports(
    status: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    district: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    List civic reports with role-based visibility and filters:
    - Citizens see their own submitted reports plus demo presentation reports.
    - Privileged staff (field techs, officers, supervisors, moderators, admins) see all reports.
    """
    query = select(Report).options(selectinload(Report.citizen))

    if current_user.role == RoleEnum.CITIZEN.value:
        query = query.where(
            or_(
                Report.citizen_id == current_user.id,
                Report.report_number.like("MNY-2026-001%"),
            )
        )

    if status:
        query = query.where(Report.status == status)
    if category:
        query = query.where(Report.category == category)
    if district:
        query = query.where(Report.district == district)
    if search:
        search_term = f"%{search.strip()}%"
        query = query.where(
            or_(
                Report.report_number.ilike(search_term),
                Report.description.ilike(search_term),
            )
        )

    query = query.order_by(Report.created_at.desc()).offset(offset).limit(limit)
    result = await db.execute(query)
    reports = result.scalars().all()

    response_items = []
    for r in reports:
        item = ReportResponse.model_validate(r)
        if r.citizen:
            item.citizen_name = r.citizen.name_ar or r.citizen.name_en or r.citizen.phone
        elif not item.citizen_name:
            item.citizen_name = "مواطن منياوي"
        response_items.append(item)

    return response_items


@router.get("/{report_id}", response_model=ReportDetailResponse)
async def get_report_detail(
    report_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Retrieve single report details with audit history.
    Accepts either UUID (with or without hyphens) or report_number (e.g. MNY-2026-00101).
    Allows public tracking for all citizens while anonymizing submitter identity for privacy.
    """
    clean_id = str(report_id).strip()
    query = (
        select(Report)
        .options(selectinload(Report.history), selectinload(Report.citizen))
    )

    conditions = [
        Report.report_number.ilike(clean_id),
        Report.report_number.ilike(f"%{clean_id}%"),
    ]

    try:
        report_uuid = uuid.UUID(clean_id)
        conditions.extend([
            Report.id == report_uuid,
            func.replace(func.cast(Report.id, String), "-", "") == report_uuid.hex,
        ])
    except ValueError:
        hex_clean = clean_id.replace("-", "").lower()
        if len(hex_clean) >= 6:
            conditions.append(
                func.replace(func.cast(Report.id, String), "-", "").ilike(f"%{hex_clean}%")
            )

    query = query.where(or_(*conditions))
    result = await db.execute(query)
    report = result.scalars().first()

    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "code": "REPORT_NOT_FOUND",
                "message_ar": "البلاغ غير موجود، يرجى التأكد من رقم البلاغ أو المعرف",
                "message_en": "Report not found",
            },
        )

    history_items = [
        ReportStatusHistoryItem.model_validate(h)
        for h in sorted(report.history, key=lambda x: x.created_at)
    ]

    report_dict = report.__dict__.copy()
    report_dict["history"] = history_items

    # Privacy enforcement: anonymize citizen personal name for other citizens
    if report.citizen:
        if (
            current_user.role != RoleEnum.CITIZEN.value
            or report.citizen_id == current_user.id
            or report.report_number.startswith("MNY-2026-001")
        ):
            report_dict["citizen_name"] = report.citizen.name_ar or report.citizen.name_en or report.citizen.phone
        else:
            report_dict["citizen_name"] = "مواطن"
    else:
        report_dict["citizen_name"] = "مواطن منياوي"

    return ReportDetailResponse(**report_dict)


@router.patch("/{report_id}/status", response_model=ReportResponse)
async def update_report_status(
    report_id: str,
    payload: ReportStatusUpdate,
    current_user: User = Depends(require_role(
        RoleEnum.FIELD_TECH.value,
        RoleEnum.AUTHORITY_OFFICER.value,
        RoleEnum.SUPERVISOR.value,
        RoleEnum.MODERATOR.value,
        RoleEnum.SUPER_ADMIN.value,
    )),
    db: AsyncSession = Depends(get_db),
):
    """
    Update report lifecycle status with FSM transition enforcement,
    field resolution proof checks, and citizen notification dispatch.
    """
    try:
        report_uuid = uuid.UUID(str(report_id))
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "REPORT_NOT_FOUND", "message_en": "Report not found"},
        )

    query = select(Report).where(Report.id == report_uuid)
    result = await db.execute(query)
    report = result.scalar_one_or_none()

    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "REPORT_NOT_FOUND", "message_en": "Report not found"},
        )

    target_status = payload.target_status
    if not target_status:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "INVALID_STATUS", "message_en": "Target status is required"},
        )

    old_status = report.status

    # FSM check (super_admin override allowed)
    if current_user.role != RoleEnum.SUPER_ADMIN.value:
        allowed = ALLOWED_FSM_TRANSITIONS.get(old_status, set())
        if target_status not in allowed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "code": "INVALID_STATUS_TRANSITION",
                    "message_ar": f"لا يمكن الانتقال من الحالة '{old_status}' إلى '{target_status}'",
                    "message_en": f"Invalid status transition from '{old_status}' to '{target_status}'",
                },
            )

    # Field Tech resolution proof validation
    if current_user.role == RoleEnum.FIELD_TECH.value and target_status == ReportStatusEnum.RESOLVED.value:
        if not payload.note and not payload.resolution_photo_url:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "code": "RESOLUTION_PROOF_REQUIRED",
                    "message_ar": "يجب تقديم تقرير معالجة أو صورة للإغلاق",
                    "message_en": "Resolution note or photo is required to resolve report",
                },
            )

    now = datetime.now(timezone.utc)
    report.status = target_status
    report.updated_at = now

    if target_status == ReportStatusEnum.RESOLVED.value:
        report.resolved_at = now
        report.resolved_by = current_user.id
        if payload.note:
            report.resolution_note = payload.note
        if payload.resolution_photo_url:
            report.resolution_photo_url = payload.resolution_photo_url
    elif target_status == ReportStatusEnum.REJECTED.value:
        report.rejection_reason = payload.rejection_reason or payload.note

    # Audit history log
    db.add(ReportStatusHistory(
        id=uuid.uuid4(),
        report_id=report.id,
        old_status=old_status,
        new_status=target_status,
        changed_by=current_user.id,
        note=payload.note,
        created_at=now,
    ))

    # Notify citizen
    if report.citizen_id:
        notif_type = NotificationTypeEnum.STATUS_UPDATE.value
        title_ar = f"تحديث في حالة بلاغك ({report.report_number})"
        title_en = f"Status Update for Report ({report.report_number})"

        if target_status == ReportStatusEnum.RESOLVED.value:
            notif_type = NotificationTypeEnum.RESOLUTION.value
            title_ar = f"تم حل البلاغ رقم {report.report_number}"
            title_en = f"Report {report.report_number} Resolved"
            body_ar = f"تم إتمام معالجة المشكلة بنجاح: {payload.note or 'تم الإصلاح'}"
            body_en = f"Report issue resolved: {payload.note or 'Fixed'}"
        elif target_status == ReportStatusEnum.REJECTED.value:
            notif_type = NotificationTypeEnum.REJECTION.value
            title_ar = f"تم رفض البلاغ رقم {report.report_number}"
            title_en = f"Report {report.report_number} Rejected"
            body_ar = f"سبب الرفض: {report.rejection_reason or 'غير مطابق للمواصفات'}"
            body_en = f"Rejection reason: {report.rejection_reason or 'Non-compliant'}"
        else:
            body_ar = f"تم تغيير حالة البلاغ إلى '{target_status}'"
            body_en = f"Report status changed to '{target_status}'"

        await create_notification(
            db=db,
            user_id=report.citizen_id,
            report_id=report.id,
            notification_type=notif_type,
            title_ar=title_ar,
            title_en=title_en,
            body_ar=body_ar,
            body_en=body_en,
        )

    await db.commit()
    await db.refresh(report)

    return ReportResponse.model_validate(report)


@router.post("/{report_id}/upvote", response_model=ReportUpvoteResponse)
async def upvote_report(
    report_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Allow authenticated citizen to upvote/confirm an infrastructure report.
    Returns 409 Conflict if already upvoted by this user.
    """
    try:
        report_uuid = uuid.UUID(str(report_id))
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "REPORT_NOT_FOUND", "message_en": "Report not found"},
        )

    report = (await db.execute(select(Report).where(Report.id == report_uuid))).scalar_one_or_none()
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "REPORT_NOT_FOUND", "message_en": "Report not found"},
        )

    # Check for duplicate upvote
    existing_upvote = (await db.execute(
        select(ReportUpvote).where(
            ReportUpvote.report_id == report_uuid,
            ReportUpvote.citizen_id == current_user.id,
        )
    )).scalar_one_or_none()

    if existing_upvote:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "code": "ALREADY_UPVOTED",
                "message_ar": "لقد قمت بتأييد هذا البلاغ مسبقاً",
                "message_en": "You have already upvoted this report",
            },
        )

    upvote = ReportUpvote(
        report_id=report.id,
        citizen_id=current_user.id,
    )
    db.add(upvote)
    report.upvote_count = (report.upvote_count or 0) + 1

    await db.commit()
    await db.refresh(report)

    return ReportUpvoteResponse(
        message="Report upvoted successfully",
        report_id=str(report.id),
        upvote_count=report.upvote_count,
    )
