"""
Fix database tables - remove old event_waitlist table
"""
from sqlalchemy import text
from db.session import engine

def fix_tables():
    """Remove old tables and ensure correct schema"""
    try:
        with engine.connect() as conn:
            # Drop old event_waitlist table if it exists
            conn.execute(text("DROP TABLE IF EXISTS event_waitlist CASCADE"))
            conn.commit()
            print("✓ Dropped old event_waitlist table")
            
        print("\n✓ Database schema fixed!")
        print("  - event_waitlist table removed (use event_participants.is_waitlist instead)")
        
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        raise

if __name__ == "__main__":
    fix_tables()
