import os
import glob

def add_business_id_to_model_creation(filepath):
    with open(filepath, 'r') as f:
        content = f.read()

    changed = False
    
    if "from app.models.db_models import" in content and "BusinessProfileModel" not in content:
        content = content.replace("from app.models.db_models import", "from app.models.db_models import BusinessProfileModel,")
        changed = True

    if "_record_activity(" in content and "business_id=b_id" not in content:
        replacement = """
    profile = db.scalar(select(BusinessProfileModel).limit(1))
    b_id = profile.business_id if profile else "default-b-id"
    db.add(
        ActivityLogModel(
            id=f"act-{uuid.uuid4().hex[:10]}",
            business_id=b_id,"""
        content = content.replace("""
    db.add(
        ActivityLogModel(
            id=f"act-{uuid.uuid4().hex[:10]}",""", replacement)
        changed = True

    if "def create_product(" in content and "business_id=b_id" not in content:
        content = content.replace("record = ProductModel(", """    profile = db.scalar(select(BusinessProfileModel).limit(1))
    b_id = profile.business_id if profile else "default-b-id"
    record = ProductModel(
        business_id=b_id,""")
        changed = True

    if "def save_scenario(" in content and "business_id=b_id" not in content:
        content = content.replace("record = ProfitScenarioModel(", """    profile = db.scalar(select(BusinessProfileModel).limit(1))
    b_id = profile.business_id if profile else "default-b-id"
    record = ProfitScenarioModel(
        business_id=b_id,""")
        changed = True

    if "def create_campaign(" in content and "business_id=b_id" not in content:
        content = content.replace("record = CampaignModel(", """    profile = db.scalar(select(BusinessProfileModel).limit(1))
    b_id = profile.business_id if profile else "default-b-id"
    record = CampaignModel(
        business_id=b_id,""")
        changed = True

    if ("def create_task(" in content or "def create_agent_task(" in content) and "business_id=b_id" not in content:
        content = content.replace("record = AgentTaskModel(", """    profile = db.scalar(select(BusinessProfileModel).limit(1))
    b_id = profile.business_id if profile else "default-b-id"
    record = AgentTaskModel(
        business_id=b_id,""")
        changed = True

    if changed:
        with open(filepath, 'w') as f:
            f.write(content)
        print(f"Updated {filepath}")

for filepath in glob.glob("E:/Antigravity/my-first-project/dukaanboost-ai/backend/app/services/*.py"):
    add_business_id_to_model_creation(filepath)
