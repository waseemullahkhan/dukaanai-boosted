import os
import glob

def fix_routes(filepath):
    with open(filepath, 'r') as f:
        content = f.read()

    changed = False

    if "BusinessProfileModel" not in content and "app.models.db_models import" in content:
        content = content.replace("from app.models.db_models import", "from app.models.db_models import BusinessProfileModel,")
        changed = True

    if "db_obj = CampaignModel(" in content and "business_id=b_id" not in content:
        content = content.replace("db_obj = CampaignModel(", """profile = db.scalar(select(BusinessProfileModel).limit(1))
    b_id = profile.business_id if profile else "default-b-id"
    db_obj = CampaignModel(
        business_id=b_id,""")
        if "from sqlalchemy import select" not in content:
            content = "from sqlalchemy import select\n" + content
        changed = True

    if changed:
        with open(filepath, 'w') as f:
            f.write(content)
        print(f"Updated {filepath}")

for filepath in glob.glob("E:/Antigravity/my-first-project/dukaanboost-ai/backend/app/api/routes/*.py"):
    fix_routes(filepath)
