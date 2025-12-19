"""
Engine builder factory.
"""
from src.workflow.huggingface_engine import HuggingFaceWorkflowEngine
from src.workflow.google_engine import build_google_engine
from src.workflow.operations import lookup_patient, verify_coverage, get_open_slots, schedule_visit
import src.infrastructure.settings as settings

def initialize_engine(provider="huggingface", access_key=None):
    """
    Initialize the appropriate workflow engine based on provider.
    """
    operations = [lookup_patient, verify_coverage, get_open_slots, schedule_visit]
    
    if provider == "huggingface":
        if not access_key:
            raise ValueError("HuggingFace access key is required.")
        return HuggingFaceWorkflowEngine(settings.HF_MODEL_NAME, access_key, operations)
    
    elif provider == "gemini":
        if not access_key:
            raise ValueError("Google API key is required.")
        return build_google_engine(access_key, operations)
    
    else:
        raise ValueError(f"Unsupported provider: {provider}")
