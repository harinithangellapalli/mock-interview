import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
client = MongoClient(MONGO_URI)
db = client["AI_Interview"]
interview_sessions_collection = db["interview_sessions"]

def check_sessions():
    # Admin ID from the screenshot looks like 'admin' (username) or a UUID. 
    # Let's just find all sessions and their statuses.
    print("Checking session statuses...")
    pipeline = [
        {"$group": {"_id": "$status", "count": {"$sum": 1}}}
    ]
    results = list(interview_sessions_collection.aggregate(pipeline))
    for r in results:
        print(f"Status: {r['_id']}, Count: {r['count']}")

if __name__ == "__main__":
    check_sessions()
