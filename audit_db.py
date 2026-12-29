import subprocess
import psycopg2
import sys

def main():
    print("Fetching DB password via gcloud (hidden)...")
    try:
        # Fetch secret using gcloud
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
            port=5433
        )
        # Ensure connection is read-only for safety
        conn.set_session(readonly=True)
        cur = conn.cursor()
        
        cur.execute("SELECT version();")
        print("\n--- Server Version ---")
        print(cur.fetchone()[0])
        
        print("\n--- Tables ---")
        cur.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public';
        """)
        tables = [row[0] for row in cur.fetchall()]
        print(tables)
        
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
            
        cur.close()
        conn.close()
        print("\nAudit completed securely.")
    except Exception as e:
        print("Database connection failed:", str(e))
        sys.exit(1)

if __name__ == "__main__":
    main()
