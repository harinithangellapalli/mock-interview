import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
client = MongoClient(MONGO_URI)
db = client["AI_Interview"]

print("Collections in AI_Interview:")
for coll in db.list_collection_names():
    count = db[coll].count_documents({})
    print(f" - {coll}: {count} docs")
