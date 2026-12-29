"""
Migration script for DukaanBoost AI - Phase 8 Step 3.
This script securely transfers data from the local SQLite database to the target Cloud SQL PostgreSQL instance,
followed by comprehensive post-migration data validation.

Important: This is a SINGLE-RUN migration script with strict destination protection.
It is NOT fully idempotent; it will explicitly abort if destination tables already exist.
In the event of a partial failure, the recovery procedure requires dropping the public schema completely before retrying.
Wait for user approval before execution.
"""

import os
import sys
import json
import shutil
import subprocess
import hashlib
from datetime import datetime, timezone
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import URL

# Import our exact application models
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.models.db_models import (
    Base, ProductModel, ProfitScenarioModel, BusinessProfileModel, 
    RevenueSnapshotModel, ActivityLogModel, CampaignModel, 
    CustomerModel, AgentTaskModel
)

SQLITE_DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'dukaanboost.db')
SQLITE_BAK_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'dukaanboost.db.bak')
SQLITE_DB_URL = f"sqlite:///{SQLITE_DB_PATH}"

def get_file_hash(filepath):
    if not os.path.exists(filepath):
        return None
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b""):
            h.update(chunk)
    return h.hexdigest()

def get_secret():
    """Retrieve the password securely from Google Secret Manager via gcloud CLI."""
    gcloud_exe = None
    known_cmd_path = r"C:\Program Files (x86)\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
    if os.path.exists(known_cmd_path):
        gcloud_exe = known_cmd_path
    else:
        gcloud_exe = shutil.which("gcloud.cmd")
                
    if not gcloud_exe:
        print("[FAIL] Google Cloud CLI launcher (gcloud.cmd) is not found.")
        sys.exit(1)

    cmd = [gcloud_exe, "secrets", "versions", "access", "latest", "--secret", "dukaanboost-db-password"]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return res.stdout.strip()
    except Exception:
        print("[FAIL] Failed to retrieve password from Secret Manager.")
        sys.exit(1)

def _normalize_value(val, col_name, col_type):
    """Normalize data types for safe cross-database record-level comparisons."""
    if val is None:
        return None
    
    # Handle JSON strings vs dicts semantic equivalence
    if col_name in ['plan', 'results', 'errors', 'goals_json'] or 'JSON' in str(col_type).upper():
        if isinstance(val, str):
            try:
                return json.loads(val)
            except ValueError:
                # If invalid JSON, do not swallow it. Return raw string so exact match fails natively if altered.
                return val
        return val
        
    # Handle DateTime precision and timezone differences
    if isinstance(val, datetime):
        # Ensure UTC. Naive datetimes are assumed UTC.
        val = val.astimezone(timezone.utc) if val.tzinfo else val.replace(tzinfo=timezone.utc)
        # Return timestamp rounded to 3 decimal places (milliseconds) to handle minor SQLite precision differences
        # while retaining meaningful precision.
        return round(val.timestamp(), 3)
        
    # Handle Float precision
    if isinstance(val, float):
        return round(val, 5)
        
    # Handle Boolean (SQLite might return 0/1 integers)
    if isinstance(val, bool) or 'BOOLEAN' in str(col_type).upper():
        return bool(val)
        
    return val

def perform_comprehensive_validation(sqlite_session, pg_session, models_to_migrate):
    """Validates all migrated records identically between SQLite and PG."""
    overall_pass = True
    print("\n[6] Post-Migration Validation...")
    
    for table_name, model in models_to_migrate:
        print(f" -> Validating table: {table_name}...")
        pk_col = model.__mapper__.primary_key[0].name
        
        sq_rows = sqlite_session.query(model).all()
        pg_rows = pg_session.query(model).all()
        
        # Build dictionaries keyed by Primary Key
        sq_dict = {getattr(r, pk_col): r for r in sq_rows}
        pg_dict = {getattr(r, pk_col): r for r in pg_rows}
        
        sq_keys = set(sq_dict.keys())
        pg_keys = set(pg_dict.keys())
        
        missing = sq_keys - pg_keys
        unexpected = pg_keys - sq_keys
        
        table_pass = True
        
        if missing:
            print(f"    [FAIL] Missing {len(missing)} records in PG. PKs: {missing}")
            table_pass = False
        if unexpected:
            print(f"    [FAIL] Unexpected {len(unexpected)} records in PG. PKs: {unexpected}")
            table_pass = False
            
        # Record-level validation for matching PKs
        mismatches = 0
        for pk in sq_keys.intersection(pg_keys):
            sq_r = sq_dict[pk]
            pg_r = pg_dict[pk]
            
            record_mismatches = []
            for col in model.__table__.columns:
                cname = col.name
                ctype = col.type
                v_sq = _normalize_value(getattr(sq_r, cname), cname, ctype)
                v_pg = _normalize_value(getattr(pg_r, cname), cname, ctype)
                
                if v_sq != v_pg:
                    record_mismatches.append(f"{cname} (SQ: {repr(v_sq)} vs PG: {repr(v_pg)})")
                    
            if record_mismatches:
                print(f"    [FAIL] Record mismatch PK={pk}: {', '.join(record_mismatches)}")
                mismatches += 1
                table_pass = False
                
        if table_pass:
            print(f"    [OK] {len(sq_keys)}/{len(sq_keys)} records match perfectly across all fields.")
        else:
            overall_pass = False
            
    return overall_pass

def _check_sequence_state(seq_name, max_id, last_val, is_called):
    """Safely checks if the actual next generated value will collide."""
    if max_id is None:
        max_id = 0
    next_val = last_val + 1 if is_called else last_val
    if max_id > 0 and next_val <= max_id:
        return False, f"Sequence {seq_name} next_val ({next_val}) is dangerously <= max_id ({max_id})."
    return True, f"Sequence {seq_name} is safely poised (next_val={next_val} > {max_id})."

def verify_sequences(pg_engine, models_to_migrate):
    """Verifies if sequence next values are safely above max IDs (read-only)."""
    print("\n[7] Verifying Sequence Integrity...")
    overall_pass = True
    with pg_engine.connect() as conn:
        for table_name, model in models_to_migrate:
            pk_col = model.__mapper__.primary_key[0]
            if pk_col.type.python_type == int:
                seq_query = text(f"SELECT pg_get_serial_sequence('{table_name}', '{pk_col.name}');")
                seq_name = conn.execute(seq_query).scalar()
                
                if seq_name:
                    max_id_query = text(f"SELECT MAX({pk_col.name}) FROM {table_name}")
                    max_id = conn.execute(max_id_query).scalar() or 0
                    
                    try:
                        seq_state_query = text(f"SELECT last_value, is_called FROM {seq_name}")
                        res = conn.execute(seq_state_query).fetchone()
                        
                        if res:
                            last_val, is_called = res[0], res[1]
                            ok, msg = _check_sequence_state(seq_name, max_id, last_val, is_called)
                            if not ok:
                                print(f"    [FAIL] {msg}")
                                overall_pass = False
                            else:
                                print(f"    [OK] {msg}")
                        else:
                            print(f"    [FAIL] Sequence {seq_name} state could not be read.")
                            overall_pass = False
                    except Exception as e:
                        print(f"    [WARNING] Could not verify sequence {seq_name} state: {e}")
                        overall_pass = False
    return overall_pass

def reset_sequences(pg_engine, models_to_migrate):
    """Executes actual sequence reset."""
    print("\n[*] Resetting Sequences...")
    with pg_engine.connect() as conn:
        for table_name, model in models_to_migrate:
            pk_col = model.__mapper__.primary_key[0]
            if pk_col.type.python_type == int:
                seq_query = text(f"SELECT pg_get_serial_sequence('{table_name}', '{pk_col.name}');")
                seq_name = conn.execute(seq_query).scalar()
                if seq_name:
                    reset_sql = text(f"""
                        SELECT setval(
                            '{seq_name}', 
                            COALESCE((SELECT MAX({pk_col.name}) FROM {table_name}), 1),
                            EXISTS (SELECT 1 FROM {table_name})
                        );
                    """)
                    try:
                        conn.execute(reset_sql)
                        conn.commit()
                        print(f"    [OK] Reset sequence {seq_name} for table {table_name}.")
                    except Exception as e:
                        print(f"    [WARNING] Failed to reset sequence {seq_name}: {e}")

def audit_and_run_migration():
    print("=== DUKAANBOOST AI MIGRATION SCRIPT ===")
    
    # --- PRECONDITIONS ---
    print("\n[1] Checking Preconditions...")
    db_hash = get_file_hash(SQLITE_DB_PATH)
    bak_hash = get_file_hash(SQLITE_BAK_PATH)
    
    if not db_hash or not bak_hash:
        print(" [FAIL] SQLite database or backup file is missing.")
        sys.exit(1)
    if db_hash != bak_hash:
        print(" [FAIL] SHA-256 mismatch between SQLite DB and Backup! Aborting.")
        sys.exit(1)
    print(" [OK] SQLite source and backup hashes match exactly.")

    print("\n[2] Connecting to PostgreSQL securely...")
    password = get_secret()
    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username="dukaanboost_app",
        password=password,
        host="127.0.0.1",
        port=5432,
        database="dukaanboost",
    )
    
    sqlite_engine = create_engine(SQLITE_DB_URL)
    pg_engine = create_engine(connection_url, pool_pre_ping=True)
    
    try:
        inspector = inspect(pg_engine)
        pg_tables = inspector.get_table_names()
    except Exception as e:
        safe_error = str(e).replace(password, "***MASKED_PASSWORD***")
        print(f" [FAIL] Failed to connect to PostgreSQL: {safe_error}")
        sys.exit(1)
        
    if len(pg_tables) > 0:
        print(f" [FAIL] PostgreSQL destination is NOT empty. Found {len(pg_tables)} tables. Aborting.")
        sys.exit(1)
    print(" [OK] Destination is empty and ready.")

    # --- SCHEMA CREATION ---
    print("\n[3] Initializing PostgreSQL Schema...")
    try:
        Base.metadata.create_all(pg_engine)
        print(" [OK] Created 8 schemas successfully.")
    except Exception as e:
        print(f" [FAIL] Schema creation failed: {e}")
        sys.exit(1)

    # --- DATA MIGRATION ---
    SqliteSession = sessionmaker(bind=sqlite_engine)
    PgSession = sessionmaker(bind=pg_engine)
    sqlite_session = SqliteSession()
    pg_session = PgSession()

    models_to_migrate = [
        ("business_profiles", BusinessProfileModel),
        ("products", ProductModel),
        ("profit_scenarios", ProfitScenarioModel),
        ("revenue_snapshots", RevenueSnapshotModel),
        ("activity_logs", ActivityLogModel),
        ("campaigns", CampaignModel),
        ("customers", CustomerModel),
        ("agent_tasks", AgentTaskModel)
    ]

    print("\n[4] Migrating Data (Table by Table)...")
    migration_success = True

    for table_name, model in models_to_migrate:
        rows = sqlite_session.query(model).all()
        print(f" -> Migrating {len(rows)} records in {table_name}...")
        
        for row in rows:
            pg_session.merge(row)
            
        try:
            pg_session.commit()
            print(f"    [OK] Committed {len(rows)} rows.")
        except Exception as e:
            pg_session.rollback()
            safe_error = str(e).replace(password, "***MASKED***")
            print(f"    [FAILED] Transaction rolled back. Error: {safe_error}")
            migration_success = False
            break

    if not migration_success:
        print("\n[!] Migration halted due to errors. Partial data exists in PG.")
        print("[!] RECOVERY PROCEDURE: You must manually execute: DROP SCHEMA public CASCADE; CREATE SCHEMA public; in PostgreSQL, then rerun this script.")
        sys.exit(1)

    # --- SEQUENCE RESET ---
    reset_sequences(pg_engine, models_to_migrate)

    # --- POST-MIGRATION VALIDATION ---
    valid = perform_comprehensive_validation(sqlite_session, pg_session, models_to_migrate)
    seq_valid = verify_sequences(pg_engine, models_to_migrate)

    if valid and seq_valid:
        print("\n=== MIGRATION COMPLETED AND VALIDATED SUCCESSFULLY ===")
    else:
        print("\n=== MIGRATION COMPLETED WITH VALIDATION FAILURES ===")
        sys.exit(1)

if __name__ == "__main__":
    audit_and_run_migration()
