import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://dasha@localhost/classmate_app")

print(f"Testing database connection to: {DATABASE_URL}")

try:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        print("✓ Database connection successful!")
        print(f"Result: {result.fetchone()}")
except Exception as e:
    print(f"✗ Database connection failed: {str(e)}")
    print(f"Error type: {type(e).__name__}")
