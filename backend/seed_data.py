"""
Seed script to create test data for development
Run with: python seed_data.py
"""
import sys
from pathlib import Path

# Add the backend directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from app.database import SessionLocal
from app.models.agency import Agency
from app.models.user import User
from app.utils.security import get_password_hash
import uuid


def seed_test_user():
    """Create a test admin user for easy login"""
    db = SessionLocal()

    try:
        # Check if test user already exists
        existing_user = db.query(User).filter(User.email == "admin@test.com").first()
        if existing_user:
            print("✅ Test user already exists!")
            print_credentials()
            return

        # Create test agency
        test_agency = Agency(
            id=uuid.uuid4(),
            name="Test Agency",
            subdomain="test",
            settings={}
        )
        db.add(test_agency)
        db.flush()

        # Create test admin user
        test_user = User(
            id=uuid.uuid4(),
            agency_id=test_agency.id,
            email="admin@test.com",
            password_hash=get_password_hash("admin123"),
            full_name="Test Admin",
            role='owner',
            is_active=True
        )
        db.add(test_user)

        db.commit()

        print("✅ Test user created successfully!")
        print_credentials()

    except Exception as e:
        print(f"❌ Error creating test user: {e}")
        db.rollback()
    finally:
        db.close()


def print_credentials():
    """Print the test credentials"""
    print("\n" + "="*50)
    print("🔐 TEST LOGIN CREDENTIALS")
    print("="*50)
    print("Email:    admin@test.com")
    print("Password: admin123")
    print("="*50 + "\n")


if __name__ == "__main__":
    seed_test_user()
