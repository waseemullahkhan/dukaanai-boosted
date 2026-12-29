import sqlite3

def verify_counts():
    conn = sqlite3.connect("./data/dukaanboost_test.db")
    c = conn.cursor()
    tables = [
        "business_profiles",
        "products",
        "customers",
        "profit_scenarios",
        "campaigns",
        "activity_logs",
        "agent_tasks",
        "revenue_snapshots"
    ]
    total = 0
    print("=== RECORD COUNTS ===")
    for table in tables:
        try:
            c.execute(f"SELECT COUNT(*) FROM {table}")
            count = c.fetchone()[0]
            print(f"{table}: {count}")
            total += count
            if table != "business_profiles":
                c.execute(f"SELECT COUNT(*) FROM {table} WHERE business_id IS NULL OR business_id = ''")
                orphans = c.fetchone()[0]
                print(f"  Orphans in {table}: {orphans}")
        except Exception as e:
            print(f"Error reading {table}: {e}")
    print(f"Total records: {total}")
    conn.close()

if __name__ == "__main__":
    verify_counts()