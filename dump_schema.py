import json
from backend.uploded import CreateSession

print(json.dumps(CreateSession.schema(), indent=2))
