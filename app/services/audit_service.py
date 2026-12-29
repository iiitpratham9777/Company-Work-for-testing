import json
import logging
import sys
from datetime import datetime, timezone

logger = logging.getLogger("audit")
logger.setLevel(logging.INFO)
if not logger.handlers:
    h = logging.StreamHandler(sys.stdout)
    h.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(h)


def audit_event(**fields):
    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        **fields,
    }
    logger.info(json.dumps(record, default=str))
