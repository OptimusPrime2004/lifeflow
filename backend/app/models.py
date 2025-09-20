from . import db
from sqlalchemy.sql import func

class Donor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(db.String(100), unique=True, nullable=False)
    organ = db.Column(db.String(50), nullable=False)
    blood_group = db.Column(db.String(10), nullable=False)
    location_hospital_id = db.Column(db.String(100), nullable=False)
    availability_time = db.Column(db.DateTime(timezone=True), server_default=func.now())
    age = db.Column(db.Integer, nullable=False)
    weight_kg = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f'<Donor {self.donor_id}>'

class Recipient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    recipient_id = db.Column(db.String(100), unique=True, nullable=False)
    organ_needed = db.Column(db.String(50), nullable=False)
    blood_group = db.Column(db.String(10), nullable=False)
    location_hospital_id = db.Column(db.String(100), nullable=False)
    
    # --- NEW FIELDS ---
    medical_status = db.Column(db.Integer, nullable=False) # Input from coordinator (e.g., 1-10 scale)
    pra_score = db.Column(db.Integer, nullable=False) # Input from coordinator (0-100)
    time_on_list_days = db.Column(db.Integer, nullable=False) # Input from coordinator
    
    # This will now be calculated and stored
    urgency_score = db.Column(db.Integer, nullable=False) 
    # ------------------

    waitlist_since = db.Column(db.DateTime(timezone=True), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    weight_kg = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f'<Recipient {self.recipient_id}>'