from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from enum import Enum

class OrganType(str, Enum):
    kidney = "kidney"
    liver = "liver"
    heart = "heart"
    lung = "lung"
    pancreas = "pancreas"

class BloodGroup(str, Enum):
    a_pos = "A+"
    a_neg = "A-"
    b_pos = "B+"
    b_neg = "B-"
    ab_pos = "AB+"
    ab_neg = "AB-"
    o_pos = "O+"
    o_neg = "O-"

class DonorProfile(BaseModel):
    """
    Data model for a new donor organ.
    """
    donor_id: str
    organ: OrganType
    blood_group: BloodGroup
    location_hospital_id: str
    availability_time: datetime
    age: int
    weight_kg: float
    
    model_config = ConfigDict(from_attributes=True)

class RecipientProfile(BaseModel):
    """
    Data model for a recipient on the waitlist.
    """
    recipient_id: str
    organ_needed: OrganType
    blood_group: BloodGroup
    location_hospital_id: str
    
    # --- NEW FIELDS ---
    medical_status: int = Field(..., ge=1, le=10) # Scale of 1 to 10
    pra_score: int = Field(..., ge=0, le=100) # Percentage 0-100
    time_on_list_days: int = Field(..., ge=0)
    # ------------------
    
    waitlist_since: datetime
    age: int
    weight_kg: float
    
    model_config = ConfigDict(from_attributes=True)