export const ar = {
  // App branding
  appName: "عين المنيا",
  appTagline: "منظومة البلاغات والخدمات البلدية الذكية - محافظة المنيا",
  governorate: "محافظة المنيا",
  
  // Navigation
  "nav.overview": "لوحة المؤشرات",
  "nav.reports": "إدارة البلاغات",
  "nav.map": "الخريطة التفاعلية",
  "nav.analytics": "التحليلات والإحصائيات",
  "nav.authorities": "الجهات والمسؤولين",
  "nav.users": "المستخدمين والأدوار",
  "nav.settings": "الإعدادات",
  "nav.logout": "تسجيل الخروج",
  
  // Categories
  "category.garbage": "تراكم القمامة",
  "category.road": "تلف الطرق",
  "category.lighting": "أعطال الإنارة",
  "category.water": "تسريبات المياه",
  "category.other": "مشكلة أخرى",
  
  // Statuses
  "status.submitted": "تم الإرسال",
  "status.ai_analyzing": "تحليل الذكاء الاصطناعي",
  "status.pending_review": "قيد المراجعة البشرية",
  "status.routed": "تم التوجيه للجهة",
  "status.in_progress": "قيد التنفيذ",
  "status.escalated": "بلاغ مصعّد",
  "status.resolved": "تم الإنجاز",
  "status.rejected": "مرفوض",
  "status.duplicate": "بلاغ مكرر",
  
  // Priorities
  "priority.critical": "حرج جداً (12 ساعة)",
  "priority.high": "عالي (24 ساعة)",
  "priority.medium": "متوسط (72 ساعة)",
  "priority.low": "منخفض (168 ساعة)",
  
  // Districts of El Minya
  "district.el_minya": "مدينة المنيا",
  "district.new_minya": "المنيا الجديدة",
  "district.mallawi": "مركز ملوي",
  "district.maghagha": "مركز مغاغة",
  "district.bani_mazar": "مركز بني مزار",
  "district.samalut": "مركز سمالوط",
  "district.abu_qurqas": "مركز أبو قرقاص",
  "district.matai": "مركز مطاي",
  "district.deir_mowas": "مركز دير مواس",
  "district.al_idwah": "مركز العدوة",
  
  // KPIs
  "kpi.total_reports": "إجمالي البلاغات",
  "kpi.resolved_rate": "نسبة الإنجاز",
  "kpi.in_progress": "قيد المعالجة",
  "kpi.escalated": "تنبيهات التصعيد",
  "kpi.avg_resolution_time": "متوسط وقت المعالجة",
  "kpi.ai_accuracy": "دقة تصنيف الذكاء الاصطناعي",
  
  // Table & Filters
  "table.report_number": "رقم البلاغ",
  "table.date": "تاريخ التسجيل",
  "table.category": "التصنيف",
  "table.priority": "الأولوية",
  "table.status": "الحالة",
  "table.district": "المركز / المنطقة",
  "table.authority": "الجهة المختصة",
  "table.actions": "الإجراءات",
  "table.search": "بحث برقم البلاغ أو العنوان...",
  "table.all_categories": "كل التصنيفات",
  "table.all_statuses": "كل الحالات",
  "table.all_priorities": "كل الأولويات",
  "table.all_districts": "كل المراكز والمدن",
  "table.export_csv": "تصدير CSV",
  "table.view": "تفاصيل",
  "table.selected": "بلاغات محددة",
  "table.bulk_resolve": "تحديث كـ منجز",
  "table.bulk_in_progress": "بدء التنفيذ",
  "table.no_results": "لا توجد بلاغات تطابق شروط البحث",
  "table.page": "صفحة",
  "table.of": "من",
  "table.prev": "السابق",
  "table.next": "التالي",

  // Report Details Modal
  "detail.title": "تفاصيل البلاغ والتحقق الفني",
  "detail.back": "إغلاق",
  "detail.description": "وصف المواطن",
  "detail.watermark_badge": "صورة موثقة بعلامة مائية رقمية (HMAC-SHA256)",
  "detail.ai_title": "نتائج فحص Gemini Vision",
  "detail.ai_confidence": "نسبة ثقة النموذج",
  "detail.ai_tags": "الكلمات الدلالية المكتشفة",
  "detail.location": "الإحداثيات الجغرافية والعنوان",
  "detail.sla_deadline": "الموعد النهائي للحل (SLA)",
  "detail.timeline": "سجل المعالجة والتغييرات",
  "detail.update_status": "تحديث حالة البلاغ",
  "detail.reassign": "إعادة التوجيه لجهة أخرى",
  "detail.resolution_note": "ملاحظات الحل / الإنجاز",
  "detail.submit_update": "حفظ التغييرات",
  "detail.saving": "جاري الحفظ...",

  // Map Page
  "map.title": "الخريطة الحية للبلاغات الميدانية",
  "map.subtitle": "تتبع جغرافي فوري لمواقع المشاكل البلدية في محافظة المنيا",
  "map.toggle_heatmap": "عرض خريطة الكثافة الحرارية",
  "map.toggle_pins": "عرض النقاط الفردية",
  "map.total_points": "إجمالي النقاط المعروضة",

  // Analytics Page
  "analytics.title": "التحليلات والمؤشرات البلدية",
  "analytics.subtitle": "بيانات وإحصائيات أداء معالجة بلاغات مراكز المنيا التسعة",
  "analytics.category_comparison": "مقارنة البلاغات حسب التصنيف (الشهر الحالي مقارنة بالشهر السابق)",
  "analytics.volume_trend": "حجم البلاغات اليومية ومعدل الإنجاز (آخر 30 يوماً)",
  "analytics.sla_compliance": "معدل الالتزام باتفاقية مستوى الخدمة (SLA) حسب الجهة",
  "analytics.status_distribution": "توزيع البلاغات حسب الحالة التشغيلية",

  // General
  language: "اللغة",
  arabic: "العربية",
  english: "English",
  login: "تسجيل الدخول",
  loading: "جاري التحميل...",
  error: "حدث خطأ أثناء تحميل البيانات",
  notifications: "التنبيهات",
  admin_user: "مدير النظام البلدي",
};
