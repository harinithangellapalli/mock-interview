import re

filepath = r'c:\Users\sagar\Downloads\mock-interview\backend\uploded.py'
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update Admin creation in startup_event
startup_event_target = '''    global EMAIL_SCHEDULER_STARTED
    # Create default admin if not exists
    try:
        row = admins_collection.find_one({"username": "admin"})
        if not row:
            hashed_pw = hash_password("admin123")
            default_email = os.getenv("BREVO_SENDER_EMAIL", "oragantisagar041@gmail.com")
            admins_collection.insert_one({
                "username": "admin",
                "password": hashed_pw,
                "email": default_email,
                "created_at": datetime.now(timezone.utc).isoformat()
            })
            print(f"Default admin created: admin / admin123 (Email: {default_email})")
        else:
            # Update email if missing
            if not row.get("email"):
                default_email = os.getenv("BREVO_SENDER_EMAIL", "oragantisagar041@gmail.com")
                admins_collection.update_one({"username": "admin"}, {"$set": {"email": default_email}})
    except Exception as e:
        print(f"Error checking/creating admin: {e}")'''

startup_event_replacement = '''    global EMAIL_SCHEDULER_STARTED
    # Create default MASTER admin if not exists
    try:
        master_row = admins_collection.find_one({"username": "master"})
        if not master_row:
            hashed_pw = hash_password("master123")
            default_email = os.getenv("BREVO_SENDER_EMAIL", "oragantisagar041@gmail.com")
            admins_collection.insert_one({
                "username": "master",
                "password": hashed_pw,
                "email": default_email,
                "role": "master",
                "subscription_plan": "master",
                "created_at": datetime.now(timezone.utc).isoformat()
            })
            print(f"Default master created: master / master123 (Email: {default_email})")
            
        row = admins_collection.find_one({"username": "admin"})
        if not row:
            hashed_pw = hash_password("admin123")
            default_email = os.getenv("BREVO_SENDER_EMAIL", "oragantisagar041@gmail.com")
            admins_collection.insert_one({
                "username": "admin",
                "password": hashed_pw,
                "email": default_email,
                "role": "tenant",
                "subscription_plan": "advance",
                "subscription_start": datetime.now(timezone.utc).isoformat(),
                "subscription_expiry": (datetime.now(timezone.utc) + timedelta(days=365)).isoformat(),
                "created_at": datetime.now(timezone.utc).isoformat()
            })
            print(f"Default admin created: admin / admin123 (Email: {default_email})")
        else:
            # Upgrade legacy admin to tenant
            update_data = {}
            if not row.get("email"): update_data["email"] = os.getenv("BREVO_SENDER_EMAIL", "oragantisagar041@gmail.com")
            if not row.get("role"): update_data["role"] = "tenant"
            if not row.get("subscription_plan"):
                update_data["subscription_plan"] = "advance"
                update_data["subscription_start"] = datetime.now(timezone.utc).isoformat()
                update_data["subscription_expiry"] = (datetime.now(timezone.utc) + timedelta(days=365)).isoformat()
            if update_data:
                admins_collection.update_one({"username": "admin"}, {"$set": update_data})
    except Exception as e:
        print(f"Error checking/creating admin: {e}")'''

content = content.replace(startup_event_target, startup_event_replacement)

# 2. Update AdminLogin and create new Master API models
admin_login_target = '''class AdminLogin(BaseModel):
    username: str
    password: str'''

admin_login_replacement = '''class AdminLogin(BaseModel):
    username: str
    password: str

class TenantCreate(BaseModel):
    username: str
    password: str
    email: str
    subscription_plan: str # "trial", "basic", "advance"

class TenantUpdate(BaseModel):
    subscription_plan: str
    add_days: int = 0
'''

content = content.replace(admin_login_target, admin_login_replacement)


# 3. Append Master API routes and update Admin Login endpoint to return subscription
# We will just append the new endpoints at the bottom of the file

new_endpoints = '''
# --------------------------------------------------------------------------------
# MASTER & SUBSCRIPTION APIs
# --------------------------------------------------------------------------------
from bson import ObjectId

@app.post("/master/login")
async def master_login(data: AdminLogin):
    user = admins_collection.find_one({"username": data.username, "role": "master"})
    if not user:
        raise HTTPException(status_code=401, detail="Invalid master credentials")
    if user["password"] != hash_password(data.password):
        raise HTTPException(status_code=401, detail="Invalid master credentials")
        
    return {
        "status": "success",
        "master_id": str(user["_id"]),
        "username": user["username"],
        "role": user["role"]
    }

@app.get("/master/tenants")
async def get_tenants(master_id: str):
    # Security check: ensure the request comes from a valid master
    master = admins_collection.find_one({"_id": ObjectId(master_id), "role": "master"})
    if not master:
        raise HTTPException(status_code=401, detail="Unauthorized")
        
    tenants = list(admins_collection.find({"role": "tenant"}))
    now = datetime.now(timezone.utc)
    
    result = []
    for t in tenants:
        exp_date = t.get("subscription_expiry")
        is_expired = False
        if exp_date:
            try:
                if now > datetime.fromisoformat(exp_date):
                    is_expired = True
            except:
                pass
                
        result.append({
            "id": str(t["_id"]),
            "username": t["username"],
            "email": t.get("email", ""),
            "subscription_plan": t.get("subscription_plan", "trial"),
            "subscription_start": t.get("subscription_start", ""),
            "subscription_expiry": t.get("subscription_expiry", ""),
            "is_expired": is_expired,
            "created_at": t.get("created_at", "")
        })
    return {"status": "success", "data": result}

@app.post("/master/tenants")
async def create_tenant(master_id: str, data: TenantCreate):
    master = admins_collection.find_one({"_id": ObjectId(master_id), "role": "master"})
    if not master:
        raise HTTPException(status_code=401, detail="Unauthorized")
        
    if admins_collection.find_one({"username": data.username}):
        raise HTTPException(status_code=400, detail="Username already exists")
        
    start = datetime.now(timezone.utc)
    if data.subscription_plan == "trial":
        expiry = start + timedelta(days=15)
    else:
        expiry = start + timedelta(days=30) # Default 1 month for basic/advance
        
    new_tenant = {
        "username": data.username,
        "password": hash_password(data.password),
        "email": data.email,
        "role": "tenant",
        "subscription_plan": data.subscription_plan,
        "subscription_start": start.isoformat(),
        "subscription_expiry": expiry.isoformat(),
        "created_at": start.isoformat()
    }
    
    admins_collection.insert_one(new_tenant)
    return {"status": "success", "message": "Tenant created successfully"}

@app.put("/master/tenants/{tenant_id}")
async def update_tenant(master_id: str, tenant_id: str, data: TenantUpdate):
    master = admins_collection.find_one({"_id": ObjectId(master_id), "role": "master"})
    if not master:
        raise HTTPException(status_code=401, detail="Unauthorized")
        
    tenant = admins_collection.find_one({"_id": ObjectId(tenant_id)})
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
        
    update_fields = {"subscription_plan": data.subscription_plan}
    
    if data.add_days > 0:
        current_expiry = tenant.get("subscription_expiry")
        now = datetime.now(timezone.utc)
        
        try:
            exp_dt = datetime.fromisoformat(current_expiry) if current_expiry else now
            if exp_dt < now:
                exp_dt = now # If already expired, start from today
            
            new_expiry = exp_dt + timedelta(days=data.add_days)
            update_fields["subscription_expiry"] = new_expiry.isoformat()
        except Exception:
            update_fields["subscription_expiry"] = (now + timedelta(days=data.add_days)).isoformat()
            
    admins_collection.update_one({"_id": ObjectId(tenant_id)}, {"$set": update_fields})
    return {"status": "success", "message": "Tenant updated successfully"}

# 4. Modify existing Admin Login endpoint to return subscription details
@app.post("/admin/login")
async def admin_login(data: AdminLogin):
    user = admins_collection.find_one({"username": data.username, "role": {"$ne": "master"}})
    if not user:
        # Fallback to check without role just in case
        user = admins_collection.find_one({"username": data.username})
        if not user:
            raise HTTPException(status_code=401, detail="Invalid username or password")
            
    if user["password"] != hash_password(data.password):
        raise HTTPException(status_code=401, detail="Invalid username or password")
        
    # Check expiry
    plan = user.get("subscription_plan", "trial")
    expiry = user.get("subscription_expiry")
    is_expired = False
    
    now = datetime.now(timezone.utc)
    if expiry:
        try:
            if now > datetime.fromisoformat(expiry):
                is_expired = True
        except:
            pass
            
    # If trial and expired, vanish (or block)
    if is_expired:
        return {
            "status": "expired",
            "message": f"Your {plan} subscription has expired. Please contact the administrator.",
            "plan": plan
        }
        
    return {
        "status": "success",
        "admin_id": str(user["_id"]),
        "username": user["username"],
        "role": user.get("role", "tenant"),
        "subscription_plan": plan,
        "subscription_expiry": expiry
    }
'''

# The previous admin login endpoint definition is likely near the top or bottom. We will replace it using regex if it exists, or just let the new one override by placing it at the bottom.
# Actually, the user's uploaded.py might already have /admin/login. Let's find it and remove it so we don't have duplicates.
content = re.sub(r'@app\.post\("/admin/login"\).*?return.*?\}', '', content, flags=re.DOTALL)

content += new_endpoints

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

print("Updated backend APIs for subscriptions.")
