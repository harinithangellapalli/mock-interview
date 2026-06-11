import json
from uploded import CreateSession

print(json.dumps(CreateSession.model_json_schema(), indent=2))
