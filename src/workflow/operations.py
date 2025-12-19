"""
Clinical workflow operations (LangChain tools).
"""
from langchain_core.tools import tool
import src.infrastructure.data_store as data_store
import src.infrastructure.activity_log as activity_log
import src.infrastructure.settings as settings
from pydantic import BaseModel, Field
from typing import Optional, List

class LookupPatientInput(BaseModel):
    name: str = Field(description="Patient name to search for (partial match supported).")

@tool("lookup_patient", args_schema=LookupPatientInput)
def lookup_patient(name: str):
    """
    Find a patient by name.
    Returns matching patients with their IDs and dates of birth.
    Use this first to obtain the patient_id for subsequent operations.
    """
    result = data_store.lookup_patient(name)
    activity_log.record_activity("lookup_patient", {"name": name}, result)
    return result

class VerifyCoverageInput(BaseModel):
    patient_id: str = Field(description="Patient's unique identifier.")

@tool("verify_coverage", args_schema=VerifyCoverageInput)
def verify_coverage(patient_id: str):
    """
    Verify insurance coverage status for a patient.
    Returns insurance ID and current status (Active/Inactive).
    """
    result = data_store.verify_coverage(patient_id)
    activity_log.record_activity("verify_coverage", {"patient_id": patient_id}, result)
    return result

class GetOpenSlotsInput(BaseModel):
    department: Optional[str] = Field(default=None, description="Medical specialty (e.g., Cardiology, Orthopedics).")
    date: Optional[str] = Field(default=None, description="Target date in YYYY-MM-DD format.")

@tool("get_open_slots", args_schema=GetOpenSlotsInput)
def get_open_slots(department: str = None, date: str = None):
    """
    Retrieve available appointment slots. Filters by department and date are optional.
    Returns slots with slot_id, physician, and time.
    For vague date requests (e.g., "sometime next week"), omit the date parameter to show all options.
    """
    result = data_store.get_open_slots(department, date)
    activity_log.record_activity("get_open_slots", {"department": department, "date": date}, result)
    return result

class ScheduleVisitInput(BaseModel):
    patient_id: str = Field(description="Patient's unique identifier.")
    slot_id: str = Field(description="Appointment slot identifier.")
    notes: Optional[str] = Field(default="", description="Visit reason or additional comments.")

@tool("schedule_visit", args_schema=ScheduleVisitInput)
def schedule_visit(patient_id: str, slot_id: str, notes: str = ""):
    """
    Schedule an appointment for a patient.
    Requires patient_id and slot_id from prior lookups.
    """
    params = {"patient_id": patient_id, "slot_id": slot_id, "notes": notes}
    
    if settings.SIMULATION_MODE:
        result = {
            "status": "SIMULATION_SUCCESS",
            "message": "Visit would be scheduled in production.",
            "data": params
        }
    else:
        result = data_store.schedule_visit(patient_id, slot_id, notes)
        
    activity_log.record_activity("schedule_visit", params, result)
    return result
