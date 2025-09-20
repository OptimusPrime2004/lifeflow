from flask import Blueprint, request, jsonify
from pydantic import ValidationError
from app.data import HOSPITALS, ORGANS, BLOOD_GROUPS

from app import db
from app.models import Donor, Recipient
from app.schemas.models import DonorProfile, RecipientProfile

# Import all agent functions
from app.agents.matching_agent import find_matches_for_donor
from app.agents.logistics_agent import calculate_logistics
from app.agents.allocation_agent import get_allocation_recommendation
from app.agents.assistant_agent import query_assistant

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
        print("\n--- PYDANTIC VALIDATION ERROR (Donor) ---")
        print(e.json())
        print("--------------------------------------\n")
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
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    try:
        recipient_profile = RecipientProfile(**data)
    except ValidationError as e:
        print("\n--- PYDANTIC VALIDATION ERROR (Recipient) ---")
        print(e.json())
        print("-------------------------------------------\n")
        return jsonify({"error": "Invalid data", "details": e.errors()}), 400
    if Recipient.query.filter_by(recipient_id=recipient_profile.recipient_id).first():
        return jsonify({"error": f"Recipient with ID {recipient_profile.recipient_id} already exists"}), 409
    medical_status_norm = recipient_profile.medical_status / 10.0
    pra_score_norm = recipient_profile.pra_score / 100.0
    time_on_list_norm = min(recipient_profile.time_on_list_days / 730.0, 1.0)
    calculated_urgency = (0.5 * medical_status_norm) + (0.3 * pra_score_norm) + (0.2 * time_on_list_norm)
    final_urgency_score = round(calculated_urgency * 100)
    new_recipient = Recipient(
        recipient_id=recipient_profile.recipient_id,
        organ_needed=recipient_profile.organ_needed.value,
        blood_group=recipient_profile.blood_group.value,
        location_hospital_id=recipient_profile.location_hospital_id,
        waitlist_since=recipient_profile.waitlist_since,
        age=recipient_profile.age,
        weight_kg=recipient_profile.weight_kg,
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


@bp.route('/donors/<string:donor_id>/matches', methods=['GET'])
def find_matches(donor_id):
    matched_recipients = find_matches_for_donor(donor_id)
    if matched_recipients is None:
        return jsonify({"error": "Donor not found"}), 404
    result = [RecipientProfile.model_validate(recipient) for recipient in matched_recipients]
    return jsonify([r.dict() for r in result]), 200


@bp.route('/logistics/calculate_route', methods=['POST'])
def get_route_info():
    data = request.get_json()
    if not data or 'origin_hospital_id' not in data or 'destination_hospital_id' not in data:
        return jsonify({"error": "Missing origin or destination"}), 400
    origin = data['origin_hospital_id']
    destination = data['destination_hospital_id']
    result = calculate_logistics(origin, destination)
    if "error" in result:
        return jsonify(result), 500
    return jsonify(result), 200


@bp.route('/donors/<string:donor_id>/allocate', methods=['GET'])
def allocate_donor(donor_id):
    donor = Donor.query.filter_by(donor_id=donor_id).first()
    if not donor:
        return jsonify({"error": "Donor not found"}), 404
    matched_recipients = find_matches_for_donor(donor_id)
    if not matched_recipients:
        return jsonify({"message": "No medically compatible recipients found."}), 200
    logistics_data = {}
    for recipient in matched_recipients:
        logistics = calculate_logistics(donor.location_hospital_id, recipient.location_hospital_id)
        logistics_data[recipient.recipient_id] = logistics
    recommendation = get_allocation_recommendation(donor, matched_recipients, logistics_data)
    if not recommendation:
        return jsonify({"message": "No suitable allocation could be determined."}), 200
    recipient_pydantic = RecipientProfile.model_validate(recommendation["recipient"])
    final_result = {
        "donor_id": donor.donor_id,
        "recommended_recipient": recipient_pydantic.dict(),
        "logistics": recommendation["logistics"],
        "allocation_score": recommendation["score"]
    }
    return jsonify(final_result), 200


@bp.route('/assistant/query', methods=['POST'])
def handle_assistant_query():
    data = request.get_json()
    if not data or 'question' not in data:
        return jsonify({"error": "No question provided"}), 400
    question = data['question']
    answer = query_assistant(question)
    return jsonify({"answer": answer}), 200
@bp.route('/options/hospitals', methods=['GET'])
def get_hospitals():
    return jsonify(HOSPITALS)

@bp.route('/options/organs', methods=['GET'])
def get_organs():
    return jsonify(ORGANS)

@bp.route('/options/blood_types', methods=['GET'])
def get_blood_types():
    return jsonify(BLOOD_GROUPS)