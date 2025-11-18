"""
Database initialization script
Run this to create all tables and seed initial admin user
"""

from sqlalchemy.orm import Session
from db.base import Base
from db.session import engine, SessionLocal
from models.user import User, UserRole, FieldOfStudy, UserStatus
from utils.security import hash_password
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_db():
    """Initialize database with tables and seed data"""
    try:
        # Import all models to ensure they're registered
        from models import user, event, conversation, message, comment, club_life, media, sponsor
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        logger.info("✓ Database tables created successfully")
        
        # Create session
        db: Session = SessionLocal()
        
        # Check if admin exists
        admin_exists = db.query(User).filter(
            User.email == "admin@radioistic.tn",
            User.role == UserRole.admin
        ).first()
        
        if not admin_exists:
            # Create default admin user
            admin_user = User(
                first_name="Admin",
                last_name="Radio ISTIC",
                email="admin@radioistic.tn",
                password=hash_password("admin123456"),  # Change this!
                phone="+216 XX XXX XXX",
                field=FieldOfStudy.GLSI,
                year=3,
                role=UserRole.admin,
                is_bureau=True,
                status=UserStatus.active,
                points=0,
                deleted=False
            )
            db.add(admin_user)
            db.commit()
            logger.info("✓ Default admin user created")
            logger.info("  Email: admin@radioistic.tn")
            logger.info("  Password: admin123456")
            logger.info("  ⚠️  CHANGE THIS PASSWORD IMMEDIATELY!")
        else:
            logger.info("✓ Admin user already exists")
        
        db.close()
        logger.info("✓ Database initialization completed successfully")
        logger.info("\n" + "="*50)
        logger.info("You can now run: python main.py")
        logger.info("="*50)
        
    except Exception as e:
        logger.error(f"✗ Database initialization failed: {str(e)}")
        raise

if __name__ == "__main__":
    init_db()
