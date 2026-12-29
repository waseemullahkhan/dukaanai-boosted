import os
filepath = "E:/Antigravity/my-first-project/dukaanboost-ai/backend/app/services/profit_service.py"
with open(filepath, "r") as f:
    content = f.read()

if "business_id=b_id" not in content:
    content = content.replace("row = ProfitScenarioModel(", """profile = db.scalar(select(BusinessProfileModel).limit(1))
    b_id = profile.business_id if profile else "default-b-id"
    row = ProfitScenarioModel(
        business_id=b_id,""")
    with open(filepath, "w") as f:
        f.write(content)
