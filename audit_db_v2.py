import subprocess
import psycopg2
import sys
import firebase_admin
from firebase_admin import auth

def main():
    print("Fetching DB password via gcloud (hidden)...")
    try:
        res = subprocess.run(
            ['gcloud.cmd', 'secrets', 'versions', 'access', 'latest', '--secret=dukaanboost-db-password'],
            capture_output=True, text=True, check=True
        )
        db_password = res.stdout.strip()
    except Exception as e:
        print("Failed to fetch secret")
        sys.exit(1)
    
    print("Connecting to production database (read-only)...")
    try:
        conn = psycopg2.connect(
            dbname="dukaanboost",
            user="dukaanboost_app",
            password=db_password,
            host="127.0.0.1",
            port=5434
        )
        conn.set_session(readonly=True)
        cur = conn.cursor()
        
        cur.execute("SELECT version();")
        print("\n--- Server Version ---")
        print(cur.fetchone()[0])
        
        cur.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public';
        """)
        tables = [row[0] for row in cur.fetchall()]
        
        print("\n--- Alembic Version ---")
        if 'alembic_version' in tables:
            cur.execute("SELECT version_num FROM alembic_version;")
            row = cur.fetchone()
            print(row[0] if row else "No revision recorded")
        else:
            print("alembic_version table not found")
            
        print("\n--- Record Counts ---")
        total_records = 0
        for table in tables:
            cur.execute(f"SELECT COUNT(*) FROM {table};")
            count = cur.fetchone()[0]
            print(f"{table}: {count}")
            total_records += count
            
        print(f"Total records across all tables: {total_records}")

        print("\n--- Business Profile Info ---")
        cur.execute("SELECT id, merchant_name, business_name, email, is_sample_profile FROM business_profiles LIMIT 1;")
        profile = cur.fetchone()
        if profile:
            print(f"ID: {profile[0]}")
            print(f"Merchant Name: {profile[1]}")
            print(f"Business Name: {profile[2]}")
            print(f"Email: {profile[3]}")
            print(f"Is Sample Profile: {profile[4]}")
            business_email = profile[3]
        else:
            print("No business profile found.")
            business_email = None
            
        cur.close()
        conn.close()

        print("\n--- Firebase User Verification ---")
        if business_email:
            try:
                firebase_admin.initialize_app()
                user = auth.get_user_by_email(business_email)
                print(f"Firebase User Found for {business_email}: UID exists.")
            except Exception as e:
                print(f"Could not find Firebase user by email or verify: {e}")
        else:
            print("Skipped Firebase verification, no email found.")

        print("\nAudit completed securely.")
    except Exception as e:
        print("Audit failed:", str(e))
        sys.exit(1)

if __name__ == "__main__":
    main()
