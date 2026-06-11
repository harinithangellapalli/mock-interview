import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", "backend", ".env"))

MONGO_URI = os.getenv("MONGO_URI")
client = MongoClient(MONGO_URI)
db = client["AI_Interview"]
interview_sessions_collection = db["interview_sessions"]

def cleanup_stale_sessions():
    print("Starting cleanup of stale 'started' sessions for all admins...")
    # Update all sessions with status 'started' to 'completed'
    result = interview_sessions_collection.update_many(
        {"status": "started"},
        {"$set": {"status": "completed", "cleanup_reason": "ghost_auto_purge"}}
    )
    print(f"Successfully cleared {result.modified_count} ghost sessions.")

if __name__ == "__main__":
    cleanup_stale_sessions()
