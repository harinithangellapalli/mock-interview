import requests
import json
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

payload = {
    "candidate_name": "Test Candidate",
    "candidate_email": "test@example.com",
    "resume_text": "Test Resume",
    "job_description": "Test Job Description",
    "admin_id": "69f983dda70e1c5bd2ec8186", # Valid ObjectId for master
    "interview_duration": 10,
    "interview_type": "Non-Technical",
    "record_video": True,
    "custom_email_html": "",
    "scheduled_start": "",
    "scheduled_end": "",
    "hr_screening": {
        "work_mode": "",
        "location": "",
        "ask_bond": False
    },
    "custom_questions": "",
    "ai_instructions": ""
}

try:
    response = requests.post("https://localhost:8000/admin/create-session", json=payload, verify=False)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"Error: {e}")
