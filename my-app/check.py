# check_env.py
import os
import sys
from dotenv import load_dotenv

# Load environment variables from .env file (must be in the same directory)
load_dotenv()

# Read secrets
ELASTIC_PASSWORD = os.getenv("ELASTIC_PASSWORD")
CLOUD_ID = os.getenv("CLOUD_ID")

print("-" * 30)

# 1. Check if the variables were loaded at all
if not CLOUD_ID:
    print("STATUS: ❌ CLOUD_ID is missing or empty.")
elif not ELASTIC_PASSWORD:
    print("STATUS: ❌ ELASTIC_PASSWORD is missing or empty.")
else:
    print("STATUS: ✅ Both variables appear to be loaded.")

# 2. Check for invisible whitespace (the most common cause of this error)
if CLOUD_ID and (CLOUD_ID.strip() != CLOUD_ID):
    print("WARNING: ⚠️ Leading or trailing whitespace detected in CLOUD_ID!")
    # Fix the Cloud ID for the test run
    CLOUD_ID = CLOUD_ID.strip()

# 3. Print the (potentially stripped) value for verification
print(f"Loaded CLOUD_ID: [{CLOUD_ID}]")
print("-" * 30)

# 4. Attempt to initialize the Elasticsearch client with the loaded ID
try:
    from elasticsearch import Elasticsearch
    
    # We use the stripped version if whitespace was detected
    db = Elasticsearch(
        cloud_id=CLOUD_ID,
        basic_auth=("elastic", ELASTIC_PASSWORD)
    )
    
    # If initialization succeeds, try to get cluster info
    info = db.info()
    print("SUCCESS: 🎉 Elasticsearch client initialized and connected!")
    print(f"Cluster Name: {info['cluster_name']}")

except ValueError as e:
    # This is the exact error you are getting
    if "Cloud ID is not properly formatted" in str(e):
        print("FAILURE: 🔴 CLOUD_ID is improperly formatted.")
        print("This confirms the string itself is corrupted (e.g., contains a hidden newline or quote).")
    else:
        print(f"FAILURE: 🔴 Initialization failed with an unexpected ValueError: {e}")
except Exception as e:
    print(f"FAILURE: 🔴 Connection failed (This could be network or wrong password): {type(e).__name__}: {e}")

print("-" * 30)
