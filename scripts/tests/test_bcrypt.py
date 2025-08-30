from passlib.context import CryptContext
import time

print("Testing bcrypt functionality...")

try:
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    test_password = "testpassword123"
    print(f"Hashing password: {test_password}")
    
    start_time = time.time()
    hashed = pwd_context.hash(test_password)
    hash_time = time.time() - start_time
    
    print(f"✓ Password hashed successfully in {hash_time:.3f}s")
    print(f"Hash: {hashed[:50]}...")
    
    # Test verification
    start_time = time.time()
    is_valid = pwd_context.verify(test_password, hashed)
    verify_time = time.time() - start_time
    
    print(f"✓ Password verification: {is_valid} in {verify_time:.3f}s")
    
except Exception as e:
    print(f"✗ Bcrypt test failed: {str(e)}")
    print(f"Error type: {type(e).__name__}")
    import traceback
    traceback.print_exc()
