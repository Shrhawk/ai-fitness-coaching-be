"""Initialize database with sample data (optional)"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import AsyncSessionLocal, init_db
from app.models import User, WorkoutSession


async def create_sample_data():
    """Create sample users and sessions for testing"""
    async with AsyncSessionLocal() as session:
        # Create sample users
        user1 = User(email="john.doe@example.com")
        user2 = User(email="jane.smith@example.com")
        
        session.add(user1)
        session.add(user2)
        await session.flush()
        
        # Create sample sessions
        session1 = WorkoutSession(user_id=user1.id, status="created")
        session2 = WorkoutSession(user_id=user1.id, status="completed")
        session3 = WorkoutSession(user_id=user2.id, status="in_progress")
        
        session.add_all([session1, session2, session3])
        await session.commit()
        
        print("✅ Sample data created successfully!")
        print(f"  - User 1: {user1.email} (ID: {user1.id})")
        print(f"  - User 2: {user2.email} (ID: {user2.id})")
        print(f"  - Created {3} workout sessions")


async def main():
    """Main initialization function"""
    print("🚀 Initializing database...")
    
    # Create tables
    await init_db()
    print("✅ Database tables created!")
    
    # Create sample data
    print("\n📝 Creating sample data...")
    await create_sample_data()
    
    print("\n✨ Database initialization complete!")


if __name__ == "__main__":
    asyncio.run(main())

