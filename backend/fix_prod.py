import os
filepath = "E:/Antigravity/my-first-project/dukaanboost-ai/backend/app/services/product_service.py"
with open(filepath, "r") as f:
    content = f.read()

content = content.replace("record = ProductModel(", """profile = db.scalar(select(BusinessProfileModel).limit(1))
    b_id = profile.business_id if profile else "default-b-id"
    record = ProductModel(
        business_id=b_id,""")
with open(filepath, "w") as f:
    f.write(content)
