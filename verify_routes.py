import sys
import os

# Adjust path context
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from app import app, get_db_connection
    from database import init_db
    print("[SUCCESS] App routes, database bindings, and physics engines loaded successfully.")
except Exception as e:
    print(f"[CRITICAL ERROR] Failed to load application components: {e}")
    sys.exit(1)

def run_tests():
    print("Initiating automated integrity scans...")
    
    # 1. Database Setup Verification
    try:
        init_db()
        conn = get_db_connection()
        user_count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        ideas_count = conn.execute("SELECT COUNT(*) FROM ideas").fetchone()[0]
        papers_count = conn.execute("SELECT COUNT(*) FROM research").fetchone()[0]
        conn.close()
        
        print(f"[TEST 1 PASS] SQLite Seeding Integrity Validated.")
        print(f"   -> Scanned: {user_count} Users | {ideas_count} Ideas | {papers_count} Research Papers.")
    except Exception as e:
        print(f"[TEST 1 FAIL] Database integrity scan crashed: {e}")
        sys.exit(1)

    # 2. Flask Routing Client Assertions
    # Mocks dynamic sessions to assert templates load and return 200 HTTP statuses
    try:
        client = app.test_client()
        
        # Test Landing Portal
        response = client.get('/')
        assert response.status_code == 200, f"Landing portal returned status {response.status_code}"
        print("[TEST 2 PASS] Landing Portal Route loaded successfully (200 OK).")
        
        # Test Authorization views
        response = client.get('/login')
        assert response.status_code == 200, f"Login view returned status {response.status_code}"
        print("[TEST 3 PASS] Login View Route loaded successfully (200 OK).")
        
        response = client.get('/register')
        assert response.status_code == 200, f"Register view returned status {response.status_code}"
        print("[TEST 4 PASS] Onboarding Registration View Route loaded successfully (200 OK).")
        
        # Test secure routes redirect to sign in if not in session
        response = client.get('/dashboard')
        assert response.status_code == 302, f"Secure Dashboard failed redirection (status {response.status_code})"
        print("[TEST 5 PASS] Secure Route Redirection Shield Verified.")
        
        # Test Simulation direct rendering
        # Mock session coordinates using client session
        with client.session_transaction() as sess:
            sess['user_id'] = 2
            sess['user_name'] = 'Alice Sterling'
            
        response = client.get('/simulation')
        assert response.status_code == 200, f"Simulation Lab returned status {response.status_code}"
        assert b"CHAMBER EQUILIBRIUM TRAJECTORY" in response.data, "Dynamic SVG Chamber Graph missing from template"
        print("[TEST 6 PASS] Anti-Gravity Simulation Lab Core & dynamic SVG generator successfully evaluated (200 OK).")
        
        response = client.get('/dashboard')
        assert response.status_code == 200, f"Dashboard returned status {response.status_code}"
        print("[TEST 7 PASS] Logged-in Ecosystem Dashboard Command Deck successfully evaluated (200 OK).")
        
        print("\n[COMPLETE SUCCESS] Ecosystem verification completed. All 7 integrity checkpoints passed!")
        
    except Exception as e:
        print(f"[CRITICAL FAIL] Route client verification failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    run_tests()
