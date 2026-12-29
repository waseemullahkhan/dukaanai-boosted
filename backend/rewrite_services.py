import os
import glob
import re

# Refactoring product_service.py
file_path = "E:/Antigravity/my-first-project/dukaanboost-ai/backend/app/services/product_service.py"
with open(file_path, "r") as f:
    content = f.read()

# Update _record_activity
content = re.sub(
    r"def _record_activity\([\s\S]*?\) -> None:",
    "def _record_activity(\n    db: Session,\n    business_id: str,\n    event_type: str,\n    title: str,\n    description: str,\n    amount_label: Optional[str] = None,\n) -> None:",
    content
)
content = re.sub(
    r"profile = db\.scalar\(select\(BusinessProfileModel\)\.limit\(1\)\)\n\s+b_id = profile\.business_id if profile else \"default-b-id\"\n\s+db\.add\(\n\s+ActivityLogModel\(\n\s+id=f\"act-\{uuid\.uuid4\(\)\.hex\[:10\]\}\",\n\s+business_id=b_id,",
    "db.add(\n        ActivityLogModel(\n            id=f\"act-{uuid.uuid4().hex[:10]}\",\n            business_id=business_id,",
    content
)

# Update get_products
content = re.sub(r"def get_products\(\n    db: Session,", "def get_products(\n    db: Session,\n    business_id: str,", content)
content = content.replace("all_rows = list(db.scalars(select(ProductModel)).all())", "all_rows = list(db.scalars(select(ProductModel).where(ProductModel.business_id == business_id)).all())")

# Update get_product_by_id
content = re.sub(r"def get_product_by_id\(\s*db: Session,\s*product_id: str\s*\) -> ProductSchema:", "def get_product_by_id(db: Session, business_id: str, product_id: str) -> ProductSchema:", content)
content = content.replace("record = db.get(ProductModel, product_id)", "record = db.scalar(select(ProductModel).where(ProductModel.id == product_id, ProductModel.business_id == business_id))")

# Update get_top_products
content = re.sub(r"def get_top_products\(\s*db: Session,\s*limit: int = 5\s*\) -> List\[ProductSchema\]:", "def get_top_products(db: Session, business_id: str, limit: int = 5) -> List[ProductSchema]:", content)
content = content.replace("select(ProductModel).order_by", "select(ProductModel).where(ProductModel.business_id == business_id).order_by")

# Update create_product
content = re.sub(r"def create_product\(\s*db: Session,\s*payload: ProductCreateSchema\s*\) -> ProductSchema:", "def create_product(db: Session, business_id: str, payload: ProductCreateSchema) -> ProductSchema:", content)
content = content.replace("existing = db.scalar(select(ProductModel).where(ProductModel.sku == payload.sku))", "existing = db.scalar(select(ProductModel).where(ProductModel.sku == payload.sku, ProductModel.business_id == business_id))")
content = re.sub(r"profile = db\.scalar\(select\(BusinessProfileModel\)\.limit\(1\)\)\n\s+b_id = profile\.business_id if profile else \"default-b-id\"\n\s+record = ProductModel\(\n\s+business_id=b_id,", "record = ProductModel(\n        business_id=business_id,", content)
content = content.replace("_record_activity(\n        db,", "_record_activity(\n        db,\n        business_id,")

# Update update_product
content = re.sub(r"def update_product\(\s*db: Session,\s*product_id: str,\s*payload: ProductUpdateSchema\s*\) -> ProductSchema:", "def update_product(db: Session, business_id: str, product_id: str, payload: ProductUpdateSchema) -> ProductSchema:", content)
content = content.replace("record = db.get(ProductModel, product_id)", "record = db.scalar(select(ProductModel).where(ProductModel.id == product_id, ProductModel.business_id == business_id))")
content = content.replace("ProductModel.id != product_id,\n            )", "ProductModel.id != product_id,\n                ProductModel.business_id == business_id\n            )")

# Update delete_product
content = re.sub(r"def delete_product\(\s*db: Session,\s*product_id: str\s*\) -> ProductDeleteResultSchema:", "def delete_product(db: Session, business_id: str, product_id: str) -> ProductDeleteResultSchema:", content)
content = content.replace("record = db.get(ProductModel, product_id)", "record = db.scalar(select(ProductModel).where(ProductModel.id == product_id, ProductModel.business_id == business_id))")

with open(file_path, "w") as f:
    f.write(content)
print(f"Updated {file_path}")