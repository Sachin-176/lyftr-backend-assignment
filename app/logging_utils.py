
import json, time, uuid
from datetime import datetime

def log_request(request, response_status, start_time, **extra):
    log = {
        "ts": datetime.utcnow().isoformat() + "Z",
        "level": "INFO",
        "request_id": str(uuid.uuid4()),
        "method": request.method,
        "path": request.url.path,
        "status": response_status,
        "latency_ms": int((time.time() - start_time) * 1000),
        **extra
    }
    print(json.dumps(log))
