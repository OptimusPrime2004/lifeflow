from flask import Blueprint, request, jsonify
from pydantic import ValidationError
from app import db
from app.models import Donor, Recipient
from app.schemas.models import DonorProfile, RecipientProfile
from app.agents.logistics_agent import calculate_logistics
from app.agents.assistant_agent import query_assistant
from app.agents.matching_agent import find_matches_for_donor
from app.agents.logistics_agent import calculate_logistics
from app.agents.allocation_agent import get_allocation_recommendation

bp = Blueprint('api', __name__)

@bp.route('/test', methods=['GET'])
def test_endpoint():
    return jsonify({"message": "API is alive and running!"}), 200

@bp.route('/start_allocation', methods=['POST'])
def start_allocation():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    try:
        donor_profile = DonorProfile(**data)
    except ValidationError as e:
        return jsonify({"error": "Invalid data", "details": e.errors()}), 400
    if Donor.query.filter_by(donor_id=donor_profile.donor_id).first():
        return jsonify({"error": f"Donor with ID {donor_profile.donor_id} already exists"}), 409
    new_donor = Donor(
        donor_id=donor_profile.donor_id,
        organ=donor_profile.organ.value,
        blood_group=donor_profile.blood_group.value,
        location_hospital_id=donor_profile.location_hospital_id,
        age=donor_profile.age,
        weight_kg=donor_profile.weight_kg
    )
    db.session.add(new_donor)
    db.session.commit()
    return jsonify({
        "message": "Donor profile received and saved successfully",
        "donor": donor_profile.dict()
    }), 201

@bp.route('/donors', methods=['GET'])
def get_donors():
    donors_from_db = Donor.query.all()
    result = [DonorProfile.model_validate(donor) for donor in donors_from_db]
    return jsonify([donor.dict() for donor in result]), 200

@bp.route('/recipients', methods=['POST'])
def create_recipient():
    """
    Adds a new recipient to the waitlist and calculates their urgency score.
    """
    data = request.get_json()
    print("--- RECEIVED RECIPIENT DATA ---") # Add this
    print(data)                              # Add this
    if not data:
        return jsonify({"error": "No data provided"}), 400

    try:
        recipient_profile = RecipientProfile(**data)
    except ValidationError as e:
        return jsonify({"error": "Invalid data", "details": e.errors()}), 400

    if Recipient.query.filter_by(recipient_id=recipient_profile.recipient_id).first():
        return jsonify({"error": f"Recipient with ID {recipient_profile.recipient_id} already exists"}), 409

    # --- URGENCY SCORE CALCULATION ---
    # We normalize medical_status (1-10) to a 0-1 scale by dividing by 10
    # We normalize pra_score (0-100) to a 0-1 scale by dividing by 100
    # We normalize time_on_list (days) to a 0-1 scale (capping at 2 years for max score)
    medical_status_norm = recipient_profile.medical_status / 10.0
    pra_score_norm = recipient_profile.pra_score / 100.0
    time_on_list_norm = min(recipient_profile.time_on_list_days / 730.0, 1.0) # Cap at 2 years

    calculated_urgency = (0.5 * medical_status_norm) + (0.3 * pra_score_norm) + (0.2 * time_on_list_norm)
    final_urgency_score = round(calculated_urgency * 100)
    # ---------------------------------

    new_recipient = Recipient(
        recipient_id=recipient_profile.recipient_id,
        organ_needed=recipient_profile.organ_needed.value,
        blood_group=recipient_profile.blood_group.value,
        location_hospital_id=recipient_profile.location_hospital_id,
        waitlist_since=recipient_profile.waitlist_since,
        age=recipient_profile.age,
        weight_kg=recipient_profile.weight_kg,
        # Save the new input fields AND the calculated score
        medical_status=recipient_profile.medical_status,
        pra_score=recipient_profile.pra_score,
        time_on_list_days=recipient_profile.time_on_list_days,
        urgency_score=final_urgency_score
    )
    
    db.session.add(new_recipient)
    db.session.commit()

    return jsonify({
        "message": "Recipient added and urgency score calculated successfully",
        "recipient": recipient_profile.dict(),
        "calculated_urgency_score": final_urgency_score
    }), 201
# --- BLOOD TYPE COMPATIBILITY LOGIC ---
def get_compatible_blood_types(donor_blood_group):
    """
    Returns a list of recipient blood types compatible with the donor's blood type.
    """
    compatibility_map = {
        "O-": ["O-", "O+", "A-", "A+", "B-", "B+", "AB-", "AB+"],
        "O+": ["O+", "A+", "B+", "AB+"],
        "A-": ["A-", "A+", "AB-", "AB+"],
        "A+": ["A+", "AB+"],
        "B-": ["B-", "B+", "AB-", "AB+"],
        "B+": ["B+", "AB+"],
        "AB-": ["AB-", "AB+"],
        "AB+": ["AB+"]
    }
    return compatibility_map.get(donor_blood_group, [])
# ------------------------------------


@bp.route('/donors/<string:donor_id>/matches', methods=['GET'])
def find_matches(donor_id):
    """
    Finds and ranks compatible recipients for a given donor.
    """
    print(f"\n--- Searching for matches for donor_id: '{donor_id}' ---")

    # 1. Find the donor by their ID
    donor = Donor.query.filter_by(donor_id=donor_id).first()
    print(f"1. Donor found in DB: {donor}") # Will be None if not found

    if not donor:
        return jsonify({"error": "Donor not found"}), 404

    # 2. Determine compatible blood types
    print(f"2. Donor details -- Organ: {donor.organ}, Blood Group: {donor.blood_group}")
    compatible_types = get_compatible_blood_types(donor.blood_group)
    print(f"3. Compatible recipient blood types for this donor: {compatible_types}")

    # 4. Find all recipients who need the same organ AND have a compatible blood type
    matched_recipients = Recipient.query.filter(
        Recipient.organ_needed == donor.organ,
        Recipient.blood_group.in_(compatible_types)
    ).order_by(Recipient.urgency_score.desc()).all()
    print(f"4. Found {len(matched_recipients)} final matches after filtering and sorting.")

    # 5. Convert the database objects to Pydantic schemas for the JSON response
    result = [RecipientProfile.model_validate(recipient) for recipient in matched_recipients]
    
    return jsonify([r.dict() for r in result]), 200
@bp.route('/logistics/calculate_route', methods=['POST'])
def get_route_info():
    data = request.get_json()
    if not data or 'origin_hospital_id' not in data or 'destination_hospital_id' not in data:
        return jsonify({"error": "Missing origin or destination"}), 400

    origin = data['origin_hospital_id']
    destination = data['destination_hospital_id']

    # Call the new master logistics function
    result = calculate_logistics(origin, destination)

    if "error" in result:
        return jsonify(result), 500

    return jsonify(result), 200
@bp.route('/assistant/query', methods=['POST'])
def handle_assistant_query():
    data = request.get_json()
    if not data or 'question' not in data:
        return jsonify({"error": "No question provided"}), 400
    
    question = data['question']
    answer = query_assistant(question)
    
    return jsonify({"answer": answer}), 200
@bp.route('/donors/<string:donor_id>/allocate', methods=['GET'])
def allocate_donor(donor_id):
    """
    Runs the full end-to-end allocation process for a donor.
    """
    print(f"\n--- ALLOCATION PROCESS STARTED for donor: {donor_id} ---") # ADD THIS LINE
    
    # Step 1: Find medically compatible matches
    matched_recipients = find_matches_for_donor(donor_id)
    donor = Donor.query.filter_by(donor_id=donor_id).first()

    if matched_recipients is None:
        return jsonify({"error": "Donor not found"}), 404
    if not matched_recipients:
        return jsonify({"message": "No medically compatible recipients found."}), 200

    # Step 2: Calculate logistics for every compatible match
    logistics_data = {}
    for recipient in matched_recipients:
        logistics = calculate_logistics(donor.location_hospital_id, recipient.location_hospital_id)
        logistics_data[recipient.recipient_id] = logistics

    # Step 3: Run the allocation agent to get the top recommendation
    recommendation = get_allocation_recommendation(donor, matched_recipients, logistics_data)
    
    if not recommendation:
        return jsonify({"message": "No suitable allocation could be determined."}), 200
    
    # Step 4: Convert the result to JSON and return it
    # We need to serialize the recipient object which is a SQLAlchemy model
    recipient_pydantic = RecipientProfile.model_validate(recommendation["recipient"])
    
    final_result = {
        "donor_id": donor.donor_id,
        "recommended_recipient": recipient_pydantic.dict(),
        "logistics": recommendation["logistics"],
        "allocation_score": recommendation["score"]
    }

    return jsonify(final_result), 200