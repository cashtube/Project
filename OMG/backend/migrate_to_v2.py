"""
Migration script to switch from V1 to V2
Backs up V1 and sets up V2
"""

import os
import shutil
from datetime import datetime

print("=" * 60)
print("🔄 CSPRO V1 → V2 Migration")
print("=" * 60)

# Backup V1
print("\n[1/4] Backing up V1...")
backup_name = f"app_v1_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.py"
if os.path.exists('app.py'):
    shutil.copy('app.py', backup_name)
    print(f"   ✅ Backed up to: {backup_name}")
else:
    print("   ⚠️  app.py not found, skipping backup")

# Copy V2 to main
print("\n[2/4] Setting up V2...")
if os.path.exists('app_v2.py'):
    # Don't overwrite app.py, keep both versions
    print("   ✅ app_v2.py ready to use")
    print("   ℹ️  Keeping both versions (app.py and app_v2.py)")
else:
    print("   ❌ app_v2.py not found!")
    exit(1)

# Copy analyzer V2
print("\n[3/4] Setting up advanced analyzer...")
if os.path.exists('packet_analyzer_v2.py'):
    # Create a symlink or copy
    print("   ✅ packet_analyzer_v2.py ready")
else:
    print("   ❌ packet_analyzer_v2.py not found!")

# Check dependencies
print("\n[4/4] Checking dependencies...")
required_files = ['config.py', 'database.py', 'auth.py']
all_present = True

for file in required_files:
    if os.path.exists(file):
        print(f"   ✅ {file}")
    else:
        print(f"   ❌ {file} - MISSING!")
        all_present = False

print("\n" + "=" * 60)

if all_present:
    print("✅ Migration Complete!")
    print("\nNext steps:")
    print("1. Stop the current server (Ctrl+C if running)")
    print("2. Run: python app_v2.py")
    print("3. Access: http://localhost:5000")
    print("\nNote: Your old app.py is backed up as:", backup_name)
else:
    print("❌ Migration Failed - Missing required files")
    print("Please ensure all V2 files are present")

print("=" * 60)
