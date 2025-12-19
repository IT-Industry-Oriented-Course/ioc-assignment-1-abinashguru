"""
Activity logging for compliance and auditing.
"""
import logging
import datetime
import json

LOG_FILE = "activity.log"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def record_activity(operation_name: str, parameters: dict, outcome: any, user_id: str = "system"):
    """
    Record every operation execution for compliance.
    """
    entry = {
        "timestamp": datetime.datetime.now().isoformat(),
        "user_id": user_id,
        "operation": operation_name,
        "parameters": parameters,
        "outcome": str(outcome)
    }
    
    logging.info(json.dumps(entry))
    
    print(f"\n[LOG] Operation: {operation_name} | Params: {parameters} | Outcome Preview: {str(outcome)[:50]}...")
