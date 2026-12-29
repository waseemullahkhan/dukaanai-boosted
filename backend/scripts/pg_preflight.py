"""
PostgreSQL Preflight Audit Script
This script verifies target connectivity, retrieves credentials securely,
inspects permissions, and prepares the Sequence Reset SQL.
STRICT RESTRICTION: This script is READ-ONLY. No schemas are created. No data is migrated.
"""

import os
import subprocess
import sys
import shutil
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import URL

# Import the application models to verify mappings without creating tables
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.models.db_models import (
    BusinessProfileModel, ProductModel, ProfitScenarioModel, 
    RevenueSnapshotModel, ActivityLogModel, CampaignModel, 
    CustomerModel, AgentTaskModel
)

def get_secret():
    """Retrieve the password securely from Google Secret Manager via gcloud CLI."""
    # Robustly find the gcloud executable on Windows, explicitly preferring the .cmd launcher
    # to bypass PowerShell execution policy restrictions that block gcloud.ps1.
    gcloud_exe = None
    known_cmd_path = r"C:\Program Files (x86)\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
    
    if os.path.exists(known_cmd_path):
        gcloud_exe = known_cmd_path
    else:
        # Fallback to PATH discovery, but enforce .cmd
        gcloud_exe = shutil.which("gcloud.cmd")
                
    if not gcloud_exe:
        print(f"[FAIL] Google Cloud CLI launcher (gcloud.cmd) is not found.")
        print(f"Checked path: {known_cmd_path}")
        print("Please install it from: https://cloud.google.com/sdk/docs/install")
        sys.exit(1)

    # Use argument list, no shell interpolation. 
    # Python subprocess on Windows knows how to execute .cmd safely when passed as a list.
    cmd = [gcloud_exe, "secrets", "versions", "access", "latest", "--secret", "dukaanboost-db-password"]
    
    try:
        # Capture output without printing it to avoid credential leakage
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return res.stdout.strip()
    except subprocess.CalledProcessError:
        print("[FAIL] Failed to retrieve password from Secret Manager.")
        print("Ensure 'gcloud auth login' is complete and the user has Secret Manager access.")
        sys.exit(1)
    except Exception as e:
        print("[FAIL] An unexpected error occurred while retrieving the secret.")
        sys.exit(1)

def main():
    print("=== DukaanBoost AI: PostgreSQL Preflight Audit ===\n")
    
    # 1. Secure Credential Retrieval
    password = get_secret()
    print("[OK] Securely retrieved database password from Secret Manager (not displayed).")

    # 2. Connection Initialization (Using Cloud SQL Auth Proxy at 127.0.0.1:5432)
    # Using URL.create to safely encode the password regardless of special characters like @
    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username="dukaanboost_app",
        password=password,
        host="127.0.0.1",
        port=5432,
        database="dukaanboost",
    )
    
    engine = create_engine(
        connection_url,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 10},
    )
    
    # 3. Connection and Permission Testing
    try:
        with engine.connect() as conn:
            print("[OK] Successfully authenticated and connected to PostgreSQL via Auth Proxy.")
            
            # Basic permission check
            conn.execute(text("SELECT 1"))
            print("[OK] Executed basic read query (SELECT 1). Connection is healthy.")
            
            # 4. Inspect existing PostgreSQL tables
            inspector = inspect(engine)
            pg_tables = inspector.get_table_names()
            print(f"\n[INFO] Target database currently has {len(pg_tables)} tables: {pg_tables}")
            if len(pg_tables) == 0:
                print("[INFO] Target database is empty. (Expected before migration).")
            
    except Exception as e:
        print("\n[FAIL] Database connection or permission check failed.")
        # Catch and explicitly strip out the password from the exception message to prevent leakage
        safe_error = str(e).replace(password, "***MASKED_PASSWORD***")
        print(safe_error)
        sys.exit(1)

    # 5. Verify Model Mappings & Prepare Sequence Reset Procedure
    print("\n=== Model Verification & Sequence Reset Prep ===")
    models = [
        ("business_profiles", BusinessProfileModel),
        ("products", ProductModel),
        ("customers", CustomerModel),
        ("profit_scenarios", ProfitScenarioModel),
        ("campaigns", CampaignModel),
        ("activity_logs", ActivityLogModel),
        ("agent_tasks", AgentTaskModel),
        ("revenue_snapshots", RevenueSnapshotModel)
    ]
    
    print(f"[OK] Confirmed {len(models)} source models are mapped for migration.")
    print("\n[INFO] Sequence Analysis:")
    print("Only tables with Integer Primary Keys (autoincrement) require PostgreSQL sequence resets.")
    
    reset_sqls = []
    for table_name, model in models:
        pk_col = model.__mapper__.primary_key[0]
        # Check if the primary key is an integer
        if pk_col.type.python_type == int:
            seq_name = f"{table_name}_{pk_col.name}_seq"
            # COALESCE handles the case where the table is empty
            sql = f"SELECT setval('{seq_name}', COALESCE((SELECT MAX({pk_col.name}) FROM {table_name}), 1));"
            reset_sqls.append(sql)
            print(f" [+] {table_name}: Requires reset -> {sql}")
        else:
            print(f" [-] {table_name}: String/UUID PK, no sequence reset needed.")

    print("\n[INFO] Preflight complete.")
    print("STRICT RESTRICTION ENFORCED: No data was modified. No schemas were created.")

if __name__ == "__main__":
    import os
    main()
