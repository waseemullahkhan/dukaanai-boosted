import glob
import re
import os

routes_dir = "E:/Antigravity/my-first-project/dukaanboost-ai/backend/app/api/routes"

for file in glob.glob(os.path.join(routes_dir, "*.py")):
    if file.endswith("__init__.py") or file.endswith("health.py"):
        continue
    
    with open(file, "r") as f:
        content = f.read()
        
    if "get_current_business" not in content:
        if "from app.core.auth import" in content:
            content = re.sub(
                r"from app\.core\.auth import (.*?)\n",
                r"from app.core.auth import \1, get_current_business\n",
                content, count=1
            )
        else:
            content = "from app.core.auth import get_current_business\n" + content
            
    # Function definitions often look like: def my_func(db: Session = Depends(get_db)):
    # We want to add business_id: str = Depends(get_current_business)
    # We'll do a regex replacement for the defs.
    # Pattern: def \w+\([^)]*\):
    
    def replacer(match):
        sig = match.group(0)
        # only add if not already there and if it's an API route (has Depends or is public?)
        # health.py is excluded.
        if "business_id: str" not in sig:
            if "db: Session =" in sig or "payload:" in sig or "request:" in sig or "req:" in sig or "product_id:" in sig or "scenario_id:" in sig or "period:" in sig:
                # insert it right after the opening parenthesis
                return sig.replace("(", "(business_id: str = Depends(get_current_business), ", 1)
        return sig

    content = re.sub(r"def \w+\([^)]*\)(\s*->[^:]+)?:", replacer, content)
    
    # Specific route adjustments
    if "dashboard.py" in file:
        content = content.replace(
            "get_dashboard_summary(db=db, period=period)",
            "get_dashboard_summary(db=db, business_id=business_id, period=period)"
        )
    if "analytics.py" in file:
        content = content.replace(
            "get_business_analytics(db=db, period=period, category=category)",
            "get_business_analytics(db=db, business_id=business_id, period=period, category=category)"
        )
    if "business.py" in file:
        content = content.replace(
            "get_business_profile(db=db)",
            "get_business_profile(db=db, business_id=business_id)"
        )
    if "products.py" in file:
        content = content.replace("get_products(\n        db=db,", "get_products(\n        db=db, business_id=business_id,")
        content = content.replace("get_product_by_id(db=db, product_id=product_id)", "get_product_by_id(db=db, business_id=business_id, product_id=product_id)")
        content = content.replace("create_product(db=db, payload=payload)", "create_product(db=db, business_id=business_id, payload=payload)")
        content = content.replace("update_product(db=db, product_id=product_id, payload=payload)", "update_product(db=db, business_id=business_id, product_id=product_id, payload=payload)")
        content = content.replace("delete_product(db=db, product_id=product_id)", "delete_product(db=db, business_id=business_id, product_id=product_id)")
    if "profit.py" in file:
        content = content.replace("list_scenarios(db=db)", "list_scenarios(db=db, business_id=business_id)")
        content = content.replace("create_scenario(db=db, payload=payload)", "create_scenario(db=db, business_id=business_id, payload=payload)")
        content = content.replace("delete_scenario(db=db, scenario_id=scenario_id)", "delete_scenario(db=db, business_id=business_id, scenario_id=scenario_id)")
    if "campaigns.py" in file:
        content = content.replace("db.query(CampaignModel).all()", "db.query(CampaignModel).filter(CampaignModel.business_id == business_id).all()")
        content = re.sub(
            r"profile = db\.scalar\(select\(BusinessProfileModel\)\.limit\(1\)\)\n\s+b_id = profile\.business_id if profile else \"default-b-id\"\n\s+db_obj = CampaignModel\(\n\s+business_id=b_id,",
            "db_obj = CampaignModel(\n        business_id=business_id,",
            content
        )
    if "customers.py" in file:
        content = content.replace("db.query(CustomerModel).all()", "db.query(CustomerModel).filter(CustomerModel.business_id == business_id).all()")
    
    with open(file, "w") as f:
        f.write(content)

print("Routes patched")