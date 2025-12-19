"""
Data access layer for healthcare resources.
"""
import pandas as pd
import uuid
from datetime import datetime
import os

RESOURCE_DIR = "resources"
PATIENTS_FILE = os.path.join(RESOURCE_DIR, "patients.csv")
SLOTS_FILE = os.path.join(RESOURCE_DIR, "slots.csv")
APPOINTMENTS_FILE = os.path.join(RESOURCE_DIR, "appointments.csv")

def _read_csv(file_path):
    if not os.path.exists(file_path):
        return pd.DataFrame()
    return pd.read_csv(file_path)

def _write_csv(df, file_path):
    df.to_csv(file_path, index=False)

def lookup_patient(name: str):
    """Find patients by name (supports partial match)."""
    df = _read_csv(PATIENTS_FILE)
    if df.empty:
        return []
    
    matches = df[df['name'].str.contains(name, case=False, na=False)]
    return matches.to_dict(orient='records')

def fetch_patient_by_id(patient_id: str):
    """Retrieve exact patient details using ID."""
    df = _read_csv(PATIENTS_FILE)
    if df.empty:
        return None
    matches = df[df['id'] == patient_id]
    if matches.empty:
        return None
    return matches.iloc[0].to_dict()

def verify_coverage(patient_id: str):
    """Verify insurance coverage for a patient."""
    patient = fetch_patient_by_id(patient_id)
    if not patient:
        return {"error": "Patient not found"}
    
    return {
        "patient_id": patient_id,
        "insurance_id": patient['insurance_id'],
        "status": patient['insurance_status']
    }

def get_open_slots(department: str = None, date_str: str = None):
    """
    Retrieve available appointment slots.
    department: Filter by specialty (optional)
    date_str: Filter by date YYYY-MM-DD (optional)
    """
    df = _read_csv(SLOTS_FILE)
    if df.empty:
        return []
    
    df['is_booked'] = df['is_booked'].astype(str).str.lower() == 'true'
    open_slots = df[~df['is_booked']]
    
    if department:
        open_slots = open_slots[open_slots['department'].str.contains(department, case=False, na=False)]
    
    if date_str:
        open_slots = open_slots[open_slots['start_time'].str.startswith(date_str)]
        
    return open_slots.to_dict(orient='records')

def schedule_visit(patient_id: str, slot_id: str, notes: str = ""):
    """Schedule a visit for a patient in a specific slot."""
    if not fetch_patient_by_id(patient_id):
        return {"error": "Patient not found"}

    slots_df = _read_csv(SLOTS_FILE)
    
    slot_indices = slots_df.index[slots_df['id'] == slot_id].tolist()
    if not slot_indices:
        return {"error": "Slot not found"}
    
    idx = slot_indices[0]
    already_booked = str(slots_df.at[idx, 'is_booked']).lower() == 'true'
    
    if already_booked:
        return {"error": "Slot already booked"}
    
    slots_df.at[idx, 'is_booked'] = True
    _write_csv(slots_df, SLOTS_FILE)
    
    appointments_df = _read_csv(APPOINTMENTS_FILE)
    new_visit = {
        "id": f"V{uuid.uuid4().hex[:6].upper()}",
        "patient_id": patient_id,
        "slot_id": slot_id,
        "status": "Confirmed",
        "notes": notes
    }
    
    appointments_df = pd.concat([appointments_df, pd.DataFrame([new_visit])], ignore_index=True)
    _write_csv(appointments_df, APPOINTMENTS_FILE)
    
    return new_visit
