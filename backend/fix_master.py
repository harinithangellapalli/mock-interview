from uploded import admins_collection, hash_password

admins_collection.update_one(
    {"username": "master"},
    {"$set": {"password": hash_password("master123")}}
)
print("Updated master password to hash_password('master123')")
