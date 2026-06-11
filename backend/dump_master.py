from uploded import admins_collection, hash_password
import json

master_user = admins_collection.find_one({"username": "master"})
if master_user:
    master_user["_id"] = str(master_user["_id"])
    print(json.dumps(master_user, indent=2))
    print("Expected hash for 'master123':", hash_password("master123"))
    print("Matches?", master_user.get("password") == hash_password("master123"))
else:
    print("Master user not found")
