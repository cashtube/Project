"""
CSPRO Launcher
Run this script to start the application.
"""
import os
import sys
import subprocess

def main():
    print("=" * 60)
    print("🚀 Starting CSPRO Network Analyzer")
    print("=" * 60)
    
    # Change into backend directory
    os.chdir('backend')
    
    # Run app
    try:
        if sys.platform == 'win32':
            os.system('python app.py')
        else:
            os.system('python3 app.py')
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()
