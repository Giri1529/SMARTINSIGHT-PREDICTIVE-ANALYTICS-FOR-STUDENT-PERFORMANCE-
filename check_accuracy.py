import sqlite3
import os
import sys
import json

# Add project root to path
sys.path.append(os.getcwd())

from src.config import DATABASE_PATH

print(f"Checking database at: {DATABASE_PATH}")

try:
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Check if model_metadata table exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='model_metadata';")
    if not cursor.fetchone():
        print("Table 'model_metadata' does not exist.")
    else:
        # Use training_date instead of timestamp
        cursor.execute("SELECT * FROM model_metadata ORDER BY training_date DESC LIMIT 1;")
        row = cursor.fetchone()
        if row:
            # Get column names
            cursor.execute("PRAGMA table_info(model_metadata);")
            columns = [info[1] for info in cursor.fetchall()]
            
            print("\nLatest Model Metadata:")
            for col, val in zip(columns, row):
                print(f"{col}: {val}")
        else:
            print("No entries found in 'model_metadata' table.")
            
    conn.close()
except Exception as e:
    print(f"Error: {e}")
