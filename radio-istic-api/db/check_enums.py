"""Check database enum types"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import text
from db.session import engine

with engine.connect() as conn:
    result = conn.execute(text("SELECT t.typname, string_agg(e.enumlabel, ', ' ORDER BY e.enumsortorder) as values FROM pg_type t JOIN pg_enum e ON t.oid = e.enumtypid WHERE t.typtype = 'e' GROUP BY t.typname"))
    print("PostgreSQL Enum Types:")
    for row in result:
        print(f"  {row[0]}: [{row[1]}]")
