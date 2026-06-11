import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
client = MongoClient(MONGO_URI)
db = client["AI_Interview"]

admin_id = "69b91dfd07a514027da3c694"

print(f"Stats for Admin ID {admin_id}:")
pipeline = [
    {"$match": {"created_by": admin_id}},
    {"$group": {"_id": "$status", "count": {"$sum": 1}}}
]
results = list(db["interview_sessions"].aggregate(pipeline))
for r in results:
    print(f" - {r['_id']}: {r['count']}")
