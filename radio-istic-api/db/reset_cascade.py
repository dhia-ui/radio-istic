"""
Drop all tables using CASCADE and recreate.
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

from sqlalchemy import text
from db.base import Base
from db.session import engine
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def reset_database_cascade():
    """Drop all tables with CASCADE and recreate them."""
    try:
        # Import all models to register them with Base
        from models import user, event, conversation, message, comment, club_life, media, sponsor
        
        # Get all table names and enum types
        with engine.connect() as conn:
            logger.info("Dropping all tables with CASCADE...")
            
            # Drop schema cascade (PostgreSQL specific)
            result = conn.execute(text("""
                SELECT tablename FROM pg_tables 
                WHERE schemaname = 'public'
            """))
            
            tables = result.fetchall()
            
            for table in tables:
                table_name = table[0]
                logger.info(f"  Dropping table: {table_name}")
                conn.execute(text(f"DROP TABLE IF EXISTS {table_name} CASCADE"))
            
            # Drop all enum types
            logger.info("Dropping all enum types...")
            result = conn.execute(text("""
                SELECT t.typname 
                FROM pg_type t 
                WHERE t.typtype = 'e'
            """))
            
            enum_types = result.fetchall()
            
            for enum_type in enum_types:
                type_name = enum_type[0]
                logger.info(f"  Dropping enum: {type_name}")
                conn.execute(text(f"DROP TYPE IF EXISTS {type_name} CASCADE"))
            
            conn.commit()
            logger.info("✓ All tables and enums dropped successfully")
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        logger.info("✓ All tables created successfully")
        
        logger.info("✅ Database reset complete!")
        
    except Exception as e:
        logger.error(f"✗ Database reset failed: {e}")
        raise

if __name__ == "__main__":
    reset_database_cascade()
