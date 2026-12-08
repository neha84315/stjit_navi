"""
STJIT Navi - Database Seeding Utility
Run this script to initialize and seed the college database:
    python database/seed_data.py
"""

import sys
import os

# Ensure project root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import db_manager

def main():
    print("=" * 60)
    print("STJIT NAVI: Initializing and Seeding Database")
    print("=" * 60)
    db_manager.init_db()
    stats = db_manager.get_stats()
    college = db_manager.get_college_info()
    print(f"College Name: {college.get('name')}")
    print(f"Address:      {college.get('address')}")
    print(f"VTU Code:     {college.get('vtu_code')}")
    print(f"Departments:  {stats.get('departments')}")
    print(f"Courses:      {stats.get('courses')}")
    print(f"Faculty:      {stats.get('faculty')}")
    print("=" * 60)
    print("Database is ready!")

if __name__ == "__main__":
    main()
