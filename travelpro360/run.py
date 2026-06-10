from app import create_app
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
app = create_app()
if __name__ == "__main__":
    print("=" * 55)
    print("  YatraVerse — Enterprise Travel Management Platform")
    print("=====================================================")
    print("  Admin   : admin@yatraverse.com  / admin123")
    print("  Agent   : agent@yatraverse.com  / agent123")
    print("  Customer: customer@yatraverse.com/ cust123")
    print("=" * 55)
    app.run(debug=True, host="0.0.0.0", port=5000)
