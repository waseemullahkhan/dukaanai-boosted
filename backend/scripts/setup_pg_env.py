import os
import shutil
import subprocess
import urllib.parse
from sqlalchemy import create_engine, text

def main():
    print("=== Configuration Setup ===")
    
    # Securely retrieve the password
    gcloud_exe = r"C:\Program Files (x86)\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
    if not os.path.exists(gcloud_exe):
        gcloud_exe = shutil.which("gcloud.cmd")
        
    if not gcloud_exe:
        print("[FAIL] gcloud.cmd not found.")
        return
        
    cmd = [gcloud_exe, "secrets", "versions", "access", "latest", "--secret", "dukaanboost-db-password"]
    try:
        pw = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.strip()
    except Exception as e:
        print("[FAIL] Secret Manager retrieval failed.")
        return
        
    # Safely encode special characters in the password for the URL
    encoded_pw = urllib.parse.quote_plus(pw)
    db_url = f"postgresql+psycopg2://dukaanboost_app:{encoded_pw}@127.0.0.1:5432/dukaanboost"
    
    env_file = r"E:\Antigravity\my-first-project\dukaanboost-ai\backend\.env"
    lines = []
    if os.path.exists(env_file):
        with open(env_file, 'r') as f:
            lines = f.readlines()
            
    new_lines = []
    for line in lines:
        if line.startswith('DATABASE_URL='): continue
        if line.startswith('SEED_SAMPLE_DATA='): continue
        if line.startswith('APP_ENV='): continue
        new_lines.append(line.rstrip('\n'))
        
    new_lines.append("APP_ENV=development")
    new_lines.append("SEED_SAMPLE_DATA=False")
    new_lines.append(f"DATABASE_URL={db_url}")
    
    with open(env_file, 'w') as f:
        f.write('\n'.join(new_lines) + '\n')
    print("[OK] Updated backend/.env securely (credentials masked).")
    
    # Reload environment to test connectivity
    import sys
    sys.path.append(r"E:\Antigravity\my-first-project\dukaanboost-ai\backend")
    from dotenv import load_dotenv
    load_dotenv(env_file, override=True)
    
    from app.core.config import get_settings
    get_settings.cache_clear()
    settings = get_settings()
    
    print(f"\n=== Database Verification ===")
    print(f"Active DB URL Driver: {settings.database_url.split(':')[0]}")
    print(f"Is SQLite? {settings.is_sqlite}")
    
    engine = create_engine(settings.database_url)
    try:
        with engine.connect() as conn:
            print("[OK] PostgreSQL connection succeeds.")
            res = conn.execute(text("SELECT current_database();")).scalar()
            print(f"Current database is: {res}")
            
            tables = ['business_profiles', 'products', 'customers', 'profit_scenarios', 'campaigns', 'activity_logs', 'agent_tasks', 'revenue_snapshots']
            total = 0
            print("Table Counts:")
            for t in tables:
                c = conn.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar()
                total += c
                print(f" - {t}: {c}")
            print(f"Total Records: {total}")
    except Exception as e:
        safe_error = str(e).replace(pw, "***MASKED***")
        print(f"[FAIL] Connectivity test failed: {safe_error}")

if __name__ == '__main__':
    main()
