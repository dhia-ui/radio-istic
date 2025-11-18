"""
Drop all tables and recreate with fresh schema.
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

from db.base import Base
from db.session import engine
from sqlalchemy import text
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def reset_database():
    """Drop all tables and recreate them."""
    try:
        logger.info("Dropping all tables...")
        
        # Import all models to register them with Base
        from models import user, event, conversation, message, comment, club_life, media, sponsor
        
        # Drop all tables
        Base.metadata.drop_all(bind=engine)
        logger.info("✓ All tables dropped successfully")
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        logger.info("✓ All tables created successfully")
        
        logger.info("✅ Database reset complete!")
        
    except Exception as e:
        logger.error(f"✗ Database reset failed: {e}")
        raise

if __name__ == "__main__":
    reset_database()
