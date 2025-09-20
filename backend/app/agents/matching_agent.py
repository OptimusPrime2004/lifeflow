from app.models import Donor, Recipient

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

def find_matches_for_donor(donor_id):
    """
    Finds and ranks compatible recipients for a given donor.
    Returns a list of Recipient objects or None if donor not found.
    """
    # 1. Find the donor by their ID
    donor = Donor.query.filter_by(donor_id=donor_id).first()
    if not donor:
        return None

    # 2. Determine compatible blood types
    compatible_types = get_compatible_blood_types(donor.blood_group)

    # 3. Find, filter, and sort recipients in a single database query
    matched_recipients = Recipient.query.filter(
        Recipient.organ_needed == donor.organ,
        Recipient.blood_group.in_(compatible_types)
    ).order_by(Recipient.urgency_score.desc()).all()
    
    return matched_recipients