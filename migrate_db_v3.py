import psycopg2
import sys

def migrate():
    # Direct host connection
    conn_str = "postgres://postgres:MRgOkaunZWN0h5gA@db.rlxnqrhlazcaxijsfnat.supabase.co:5432/postgres?sslmode=require"
    
    conn = None
    try:
        print("Connecting to database via direct host...")
        conn = psycopg2.connect(conn_str, connect_timeout=10)
        conn.autocommit = True
        cur = conn.cursor()
        
        print("Checking if 'job_role' column exists in 'reference_contacts'...")
        cur.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='reference_contacts' AND column_name='job_role';
        """)
        
        if not cur.fetchone():
            print("Adding 'job_role' column...")
            cur.execute("ALTER TABLE reference_contacts ADD COLUMN job_role VARCHAR(200);")
            print("Column added successfully!")
        else:
            print("Column 'job_role' already exists.")
            
        cur.close()
    except Exception as e:
        print(f"Migration error: {e}")
        sys.exit(1)
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    migrate()
