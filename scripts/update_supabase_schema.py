import os
import sys
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

from dotenv import load_dotenv

root_dir = Path(__file__).resolve().parent.parent
load_dotenv(root_dir / '.env')

from sqlalchemy import create_engine, text

raw_db_url = os.getenv("DATABASE_URL") or os.getenv("SUPABASE_DATABASE_URL")
if not raw_db_url:
    print("[ERROR] No DATABASE_URL found in .env")
    sys.exit(1)

if raw_db_url.startswith("postgres://"):
    raw_db_url = raw_db_url.replace("postgres://", "postgresql://", 1)

print("Connecting to Supabase PostgreSQL...", flush=True)
engine = create_engine(
    raw_db_url,
    connect_args={"sslmode": "require", "connect_timeout": 15}
)

with engine.connect() as conn:
    print("[OK] Successfully connected to Supabase PostgreSQL!", flush=True)

    # 1. Check/Add validity_days to institution
    cols_res = conn.execute(text("""
        SELECT column_name 
        FROM information_schema.columns 
        WHERE table_name = 'institution';
    """)).fetchall()
    cols = [r[0] for r in cols_res]
    print(f"Current institution columns: {cols}", flush=True)

    if 'validity_days' not in cols:
        print("Adding column 'validity_days' to 'institution' table...", flush=True)
        conn.execute(text("ALTER TABLE institution ADD COLUMN validity_days INTEGER DEFAULT 10;"))
        conn.commit()
        print("[OK] Added 'validity_days' column to institution.", flush=True)
    else:
        print("[INFO] 'validity_days' column already exists in institution.", flush=True)

    # 2. Check/Create renewal_request table
    tables_res = conn.execute(text("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public' AND table_name = 'renewal_request';
    """)).fetchall()

    if not tables_res:
        print("Creating 'renewal_request' table in Supabase...", flush=True)
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS renewal_request (
                id SERIAL PRIMARY KEY,
                institution_id INTEGER REFERENCES institution(id) ON DELETE SET NULL,
                institution_name VARCHAR(150) NOT NULL,
                host_name VARCHAR(100) DEFAULT '',
                email VARCHAR(120) DEFAULT '',
                requested_days INTEGER DEFAULT 10,
                message TEXT,
                status VARCHAR(50) DEFAULT 'pending',
                created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
            );
        """))
        conn.commit()
        print("[OK] Created 'renewal_request' table in Supabase successfully!", flush=True)
    else:
        print("[INFO] 'renewal_request' table already exists in Supabase.", flush=True)

    # 3. Check/Add host_name to room
    room_cols_res = conn.execute(text("""
        SELECT column_name 
        FROM information_schema.columns 
        WHERE table_name = 'room';
    """)).fetchall()
    room_cols = [r[0] for r in room_cols_res]
    print(f"Current room columns: {room_cols}", flush=True)

    if 'host_name' not in room_cols:
        print("Adding column 'host_name' to 'room' table in Supabase...", flush=True)
        conn.execute(text("ALTER TABLE room ADD COLUMN host_name VARCHAR(100) DEFAULT '';"))
        conn.commit()
        print("[OK] Added 'host_name' column to room in Supabase successfully!", flush=True)
    else:
        print("[INFO] 'host_name' column already exists in room.", flush=True)

    # 4. Verify total institutions and rooms
    count_inst = conn.execute(text("SELECT COUNT(*) FROM institution;")).scalar()
    count_rooms = conn.execute(text("SELECT COUNT(*) FROM room;")).scalar()
    print(f"Total institutions currently in Supabase: {count_inst}", flush=True)
    print(f"Total rooms currently in Supabase: {count_rooms}", flush=True)

    print("\n[SUCCESS] Supabase database schema updated and fully synchronized successfully!", flush=True)
