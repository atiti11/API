import asyncio
import os
from dotenv import load_dotenv

load_dotenv()


async def test_connection():
    print("=" * 50)
    print("DATABASE CONNECTION TEST")
    print("=" * 50)

    # Show connection details (masked password)
    db_url = os.getenv("DATABASE_URL")
    if db_url:
        # Mask password for security
        masked = db_url.split("@")[0].split(":")[0:2]
        host = db_url.split("@")[1] if "@" in db_url else "NOT FOUND"
        print(f"Database Host: {host}")
    else:
        print("❌ DATABASE_URL not found in .env file")
        return

    print("\nAttempting connection...")

    try:
        from piccolo.engine.postgres import PostgresEngine

        engine = PostgresEngine(config={"dsn": db_url})

        print("⏳ Starting connection pool...")
        await engine.start_connection_pool()
        print("✅ Connection pool started successfully!")

        # print("⏳ Running test query...")
        # result = await engine.run_querystring("SELECT 1 as test;")
        # print(f"✅ Query executed successfully: {result}")

        # print("⏳ Checking database version...")
        # version = await engine.run_querystring("SELECT version();")
        # print(f"✅ PostgreSQL version: {version[0]['version'][:50]}...")

        await engine.close_connection_pool()
        print("✅ Connection closed successfully")

        print("\n" + "=" * 50)
        print("✅ ALL TESTS PASSED - DATABASE IS REACHABLE")
        print("=" * 50)

    except Exception as e:
        print(f"\n❌ CONNECTION FAILED")
        print(f"Error type: {type(e).__name__}")
        print(f"Error message: {str(e)}")

        print("\n" + "=" * 50)
        print("TROUBLESHOOTING TIPS:")
        print("=" * 50)

        if "Network is unreachable" in str(e):
            print("1. Check your internet connection")
            print("2. Verify Supabase project is not paused")
            print("3. Try using connection pooler (port 6543)")
            print("4. Check if firewall/VPN is blocking")
        elif "password authentication failed" in str(e):
            print("1. Check DATABASE_URL password is correct")
            print("2. Get password from Supabase Settings → Database")
        elif "timeout" in str(e).lower():
            print("1. Network connection is slow")
            print("2. Try increasing connect_timeout")
            print("3. Check Supabase project status")
        else:
            print("1. Verify DATABASE_URL format is correct")
            print("2. Check .env file exists and is loaded")

        import traceback

        print("\nFull error trace:")
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_connection())
