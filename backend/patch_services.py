import glob
import re
import os

def patch_services():
    services_dir = "E:/Antigravity/my-first-project/dukaanboost-ai/backend/app/services"
    
    # 1. dashboard_service.py
    path = os.path.join(services_dir, "dashboard_service.py")
    with open(path, "r") as f:
        content = f.read()
    content = re.sub(
        r"def get_dashboard_summary\(db: Session, period: PeriodKey = \"30d\"\) -> DashboardSummarySchema:",
        "def get_dashboard_summary(db: Session, business_id: str, period: PeriodKey = \"30d\") -> DashboardSummarySchema:",
        content
    )
    content = content.replace(
        "list(db.scalars(select(ProductModel)).all())",
        "list(db.scalars(select(ProductModel).where(ProductModel.business_id == business_id)).all())"
    )
    content = content.replace(
        "select(RevenueSnapshotModel)\n        .where(RevenueSnapshotModel.period == period)",
        "select(RevenueSnapshotModel)\n        .where(RevenueSnapshotModel.business_id == business_id, RevenueSnapshotModel.period == period)"
    )
    content = content.replace(
        "select(ActivityLogModel).order_by(ActivityLogModel.created_at.desc()).limit(6)",
        "select(ActivityLogModel).where(ActivityLogModel.business_id == business_id).order_by(ActivityLogModel.created_at.desc()).limit(6)"
    )
    content = content.replace(
        "get_top_products(db, limit=5)",
        "get_top_products(db, business_id=business_id, limit=5)"
    )
    with open(path, "w") as f:
        f.write(content)
        
    # 2. analytics_service.py
    path = os.path.join(services_dir, "analytics_service.py")
    with open(path, "r") as f:
        content = f.read()
    content = re.sub(
        r"def get_business_analytics\(db: Session, period: PeriodKey = \"30d\", category: Optional\[str\] = None\) -> BusinessAnalyticsSchema:",
        "def get_business_analytics(db: Session, business_id: str, period: PeriodKey = \"30d\", category: Optional[str] = None) -> BusinessAnalyticsSchema:",
        content
    )
    content = content.replace(
        "select(ProductModel)",
        "select(ProductModel).where(ProductModel.business_id == business_id)"
    )
    with open(path, "w") as f:
        f.write(content)
        
    # 3. business_service.py
    path = os.path.join(services_dir, "business_service.py")
    with open(path, "r") as f:
        content = f.read()
    content = re.sub(
        r"def get_business_profile\(db: Session\) -> BusinessProfileSchema:",
        "def get_business_profile(db: Session, business_id: str) -> BusinessProfileSchema:",
        content
    )
    content = content.replace(
        "db.scalar(select(BusinessProfileModel).limit(1))",
        "db.scalar(select(BusinessProfileModel).where(BusinessProfileModel.business_id == business_id))"
    )
    with open(path, "w") as f:
        f.write(content)

if __name__ == "__main__":
    patch_services()
    print("Services patched")
