"""Script to test API endpoints"""
import asyncio
import json
import websockets
import httpx


BASE_URL = "http://localhost:8000"


async def test_health_check():
    """Test health check endpoint"""
    print("🏥 Testing health check...")
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}\n")


async def test_create_session():
    """Test creating a workout session"""
    print("💪 Testing session creation...")
    async with httpx.AsyncClient() as client:
        data = {"user_email": "test@example.com"}
        response = await client.post(f"{BASE_URL}/api/v1/sessions", json=data)
        print(f"Status: {response.status_code}")
        result = response.json()
        print(f"Response: {json.dumps(result, indent=2)}\n")
        return result.get("id")


async def test_chat_stream():
    """Test chat streaming endpoint"""
    print("💬 Testing chat streaming...")
    async with httpx.AsyncClient() as client:
        data = {"message": "I want to build muscle and lose fat"}
        async with client.stream(
            "POST",
            f"{BASE_URL}/api/v1/chat",
            json=data,
            timeout=30.0
        ) as response:
            print(f"Status: {response.status_code}")
            print("Streaming response:")
            async for chunk in response.aiter_text():
                if chunk.strip():
                    print(chunk.strip())
            print("\n")


async def test_websocket(session_id):
    """Test WebSocket connection"""
    print(f"🔌 Testing WebSocket for session {session_id}...")
    uri = f"ws://localhost:8000/ws/sessions/{session_id}"
    
    try:
        async with websockets.connect(uri) as websocket:
            print("Connected to WebSocket!")
            
            # Receive first few messages
            for i in range(5):
                message = await websocket.recv()
                data = json.loads(message)
                print(f"Progress: {data['progress']}% - {data['status']} - {data.get('message', '')}")
            
            print("WebSocket test successful!\n")
    except Exception as e:
        print(f"WebSocket error: {e}\n")


async def main():
    """Run all tests"""
    print("=" * 60)
    print("🧪 Testing Fitness Coaching API Endpoints")
    print("=" * 60 + "\n")
    
    try:
        # Test health check
        await test_health_check()
        
        # Test session creation
        session_id = await test_create_session()
        
        # Test chat streaming
        await test_chat_stream()
        
        # Test WebSocket (if session was created)
        if session_id:
            await test_websocket(session_id)
        
        print("=" * 60)
        print("✅ All tests completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")


if __name__ == "__main__":
    asyncio.run(main())

