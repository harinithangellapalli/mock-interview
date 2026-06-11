import os
from dotenv import load_dotenv

# Try loading from the backend directory specifically
load_dotenv(os.path.join(os.getcwd(), '.env'))

print(f"DEBUG_CWD: {os.getcwd()}")
print(f"DEBUG_ENV_FILE: {os.path.join(os.getcwd(), '.env')}")
print(f"MONGO_URI: {os.getenv('MONGO_URI')}")
print(f"BREVO_API_KEY: {os.getenv('BREVO_API_KEY')[:10] if os.getenv('BREVO_API_KEY') else 'None'}")
