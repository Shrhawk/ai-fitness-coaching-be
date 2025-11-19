#!/usr/bin/env python3
"""
Comprehensive verification script for the Fitness Coaching Backend API.

Verifies:
1. Environment variables loaded from .env
2. Database connection
3. Alembic migrations status
4. All components initialization
"""
import sys
import asyncio
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def print_header(title):
    """Print formatted header"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def print_success(message):
    """Print success message"""
    print(f"✅ {message}")


def print_error(message):
    """Print error message"""
    print(f"❌ {message}")


def print_info(key, value):
    """Print info line"""
    print(f"   {key}: {value}")


def verify_env_variables():
    """Verify environment variables are loaded"""
    print_header("1. Environment Variables")
    
    try:
        from app.config import get_settings
        
        settings = get_settings()
        
        print_success("Settings loaded successfully from .env")
        print_info("DATABASE_URL", settings.DATABASE_URL)
        print_info("DATABASE_URL_SYNC", settings.DATABASE_URL_SYNC)
        print_info("APP_ENV", settings.APP_ENV)
        print_info("LOG_LEVEL", settings.LOG_LEVEL)
        print_info("JWT_ALGORITHM", settings.JWT_ALGORITHM)
        print_info("JWT_SECRET", f"{settings.JWT_SECRET_KEY[:20]}..." if len(settings.JWT_SECRET_KEY) > 20 else "***")
        print_info("OPENAI_API_KEY", "Set ✓" if settings.OPENAI_API_KEY else "Not set (will simulate)")
        
        return True
    except Exception as e:
        print_error(f"Failed to load settings: {e}")
        return False


async def verify_database_connection():
    """Verify database connection works"""
    print_header("2. Database Connection")
    
    try:
        from app.database import engine, AsyncSessionLocal
        from sqlalchemy import text
        
        # Test connection
        async with AsyncSessionLocal() as session:
            # Execute a simple query
            result = await session.execute(text("SELECT 1"))
            result.fetchone()
        
        print_success("Database connection successful")
        print_info("Engine", str(engine.url).split('?')[0])
        print_info("Dialect", engine.dialect.name)
        
        return True
    except Exception as e:
        print_error(f"Database connection failed: {e}")
        return False


def verify_migrations():
    """Verify Alembic migrations status"""
    print_header("3. Alembic Migrations")
    
    try:
        from alembic.config import Config
        from alembic.script import ScriptDirectory
        from alembic.runtime.migration import MigrationContext
        from sqlalchemy import create_engine
        from app.config import get_settings
        
        settings = get_settings()
        
        # Get Alembic config
        alembic_cfg = Config("alembic.ini")
        script = ScriptDirectory.from_config(alembic_cfg)
        
        # Get current revision
        engine = create_engine(settings.DATABASE_URL_SYNC)
        with engine.connect() as connection:
            context = MigrationContext.configure(connection)
            current_rev = context.get_current_revision()
        
        # Get head revision
        head_rev = script.get_current_head()
        
        print_success("Migration system configured")
        print_info("Current revision", current_rev or "None (empty database)")
        print_info("Head revision", head_rev)
        
        if current_rev == head_rev:
            print_success("Database is up to date!")
        else:
            print_error(f"Database needs migration! Run: alembic upgrade head")
            return False
        
        # List all migrations
        revisions = list(script.walk_revisions())
        print_info("Total migrations", len(revisions))
        
        for rev in reversed(revisions):
            print(f"      • {rev.revision[:8]} - {rev.doc}")
        
        return True
    except Exception as e:
        print_error(f"Migration verification failed: {e}")
        return False


async def verify_models():
    """Verify models can be instantiated"""
    print_header("4. Database Models")
    
    try:
        from app.models import User, WorkoutSession
        from app.database import AsyncSessionLocal
        import uuid
        
        # Test creating instances (without saving)
        user = User(email="verify@example.com")
        session = WorkoutSession(user_id=uuid.uuid4(), status="created")
        
        print_success("Models loaded successfully")
        print_info("User model", "✓")
        print_info("WorkoutSession model", "✓")
        
        # Check if tables exist
        async with AsyncSessionLocal() as db:
            # Try to count records
            from sqlalchemy import select, func
            user_count = await db.scalar(select(func.count()).select_from(User))
            session_count = await db.scalar(select(func.count()).select_from(WorkoutSession))
            
            print_info("Users in database", user_count)
            print_info("Sessions in database", session_count)
        
        return True
    except Exception as e:
        print_error(f"Models verification failed: {e}")
        return False


def verify_services():
    """Verify services can be initialized"""
    print_header("5. Service Layer")
    
    try:
        from app.services.auth_service import AuthService
        from app.services.chat_service import ChatService
        
        auth = AuthService()
        chat = ChatService()
        
        print_success("Services initialized successfully")
        print_info("AuthService", "✓")
        print_info("ChatService", "✓")
        print_info("Chat mode", "Real OpenAI API" if chat.use_real_api else "Simulation")
        
        return True
    except Exception as e:
        print_error(f"Services verification failed: {e}")
        return False


def verify_api_routes():
    """Verify API routes are registered"""
    print_header("6. API Routes")
    
    try:
        from app.main import app
        
        routes = [
            {"path": route.path, "methods": list(route.methods)} 
            for route in app.routes 
            if hasattr(route, 'methods')
        ]
        
        print_success(f"Found {len(routes)} HTTP routes")
        
        expected_routes = [
            ("/", ["GET"]),
            ("/health", ["GET"]),
            ("/api/v1/sessions", ["POST"]),
            ("/api/v1/chat", ["POST"]),
        ]
        
        for exp_path, exp_methods in expected_routes:
            found = any(r["path"] == exp_path for r in routes)
            if found:
                print_info(f"{exp_path}", "✓")
            else:
                print_error(f"{exp_path} not found")
        
        # Check WebSocket
        ws_routes = [route for route in app.routes if hasattr(route, 'path') and '/ws/' in route.path]
        print_info("WebSocket routes", len(ws_routes))
        
        return True
    except Exception as e:
        print_error(f"API routes verification failed: {e}")
        return False


def verify_dependencies():
    """Verify all required dependencies are installed"""
    print_header("7. Dependencies")
    
    required_packages = [
        "fastapi",
        "uvicorn",
        "sqlalchemy",
        "alembic",
        "pydantic",
        "openai",
        "pytest",
        "httpx",
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
            print_info(package, "✓")
        except ImportError:
            print_error(f"{package} not installed")
            missing.append(package)
    
    if missing:
        print_error(f"Missing packages: {', '.join(missing)}")
        return False
    
    print_success("All required dependencies installed")
    return True


async def main():
    """Run all verifications"""
    print("\n" + "="*60)
    print("  🏋️ FITNESS COACHING BACKEND - SETUP VERIFICATION")
    print("="*60)
    
    results = {}
    
    # Run all verifications
    results['env'] = verify_env_variables()
    results['db'] = await verify_database_connection()
    results['migrations'] = verify_migrations()
    results['models'] = await verify_models()
    results['services'] = verify_services()
    results['routes'] = verify_api_routes()
    results['deps'] = verify_dependencies()
    
    # Print summary
    print_header("VERIFICATION SUMMARY")
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    
    for check, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {check.upper()}")
    
    print(f"\n{'='*60}")
    print(f"  TOTAL: {passed}/{total} checks passed")
    print(f"{'='*60}\n")
    
    if passed == total:
        print("🎉 All verifications passed! System is ready to use.")
        print("\n📝 Next steps:")
        print("   1. Run tests: pytest -v")
        print("   2. Start server: uvicorn app.main:app --reload")
        print("   3. Visit docs: http://localhost:8000/docs")
        print()
        return 0
    else:
        print("⚠️  Some verifications failed. Please fix the issues above.")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)

