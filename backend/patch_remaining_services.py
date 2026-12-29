import re
import os

services_dir = "E:/Antigravity/my-first-project/dukaanboost-ai/backend/app/services"

# product_service.py
path = os.path.join(services_dir, "product_service.py")
with open(path, "r") as f:
    content = f.read()

# remove profile = db.scalar(select(BusinessProfileModel).limit(1))
content = re.sub(
    r"profile = db\.scalar\(select\(BusinessProfileModel\)\.limit\(1\)\)\n\s+b_id = profile\.business_id if profile else \"default-b-id\"\n",
    "",
    content
)
content = content.replace("business_id=b_id", "business_id=business_id")
content = content.replace("business_id=b_id,", "business_id=business_id,")
content = content.replace("db,\n        b_id,", "db,\n        business_id,")

# ensure signatures have business_id
if "def get_products(\n    db: Session,\n    search:" in content:
    content = content.replace(
        "def get_products(\n    db: Session,\n    search:", 
        "def get_products(\n    db: Session,\n    business_id: str,\n    search:"
    )

if "get_product_by_id(db: Session, product_id: str)" in content:
    content = content.replace(
        "get_product_by_id(db: Session, product_id: str)", 
        "get_product_by_id(db: Session, business_id: str, product_id: str)"
    )

if "create_product(db: Session, payload: ProductCreateSchema)" in content:
    content = content.replace(
        "create_product(db: Session, payload: ProductCreateSchema)", 
        "create_product(db: Session, business_id: str, payload: ProductCreateSchema)"
    )

if "update_product(db: Session, product_id: str, payload: ProductUpdateSchema)" in content:
    content = content.replace(
        "update_product(db: Session, product_id: str, payload: ProductUpdateSchema)", 
        "update_product(db: Session, business_id: str, product_id: str, payload: ProductUpdateSchema)"
    )

if "delete_product(db: Session, product_id: str)" in content:
    content = content.replace(
        "delete_product(db: Session, product_id: str)", 
        "delete_product(db: Session, business_id: str, product_id: str)"
    )

with open(path, "w") as f:
    f.write(content)

# profit_service.py
path = os.path.join(services_dir, "profit_service.py")
with open(path, "r") as f:
    content = f.read()

content = re.sub(
    r"profile = db\.scalar\(select\(BusinessProfileModel\)\.limit\(1\)\)\n\s+b_id = profile\.business_id if profile else \"default-b-id\"\n",
    "",
    content
)
content = content.replace("business_id=b_id", "business_id=business_id")

if "list_scenarios(db: Session) -> ProfitScenarioListSchema:" in content:
    content = content.replace(
        "list_scenarios(db: Session)", 
        "list_scenarios(db: Session, business_id: str)"
    )
    content = content.replace(
        "select(ProfitScenarioModel).order_by",
        "select(ProfitScenarioModel).where(ProfitScenarioModel.business_id == business_id).order_by"
    )

if "create_scenario(db: Session, payload: ProfitScenarioCreateSchema)" in content:
    content = content.replace(
        "create_scenario(db: Session, payload: ProfitScenarioCreateSchema)", 
        "create_scenario(db: Session, business_id: str, payload: ProfitScenarioCreateSchema)"
    )

if "delete_scenario(db: Session, scenario_id: str)" in content:
    content = content.replace(
        "delete_scenario(db: Session, scenario_id: str)", 
        "delete_scenario(db: Session, business_id: str, scenario_id: str)"
    )
    content = content.replace(
        "row = db.get(ProfitScenarioModel, scenario_id)",
        "row = db.scalar(select(ProfitScenarioModel).where(ProfitScenarioModel.id == scenario_id, ProfitScenarioModel.business_id == business_id))"
    )

with open(path, "w") as f:
    f.write(content)
print("Product & Profit services patched")