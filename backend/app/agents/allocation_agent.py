from datetime import datetime

def calculate_allocation_score(recipient, donor, logistics):
    """
    Calculates a final score for a potential match based on multiple factors.
    """
    score = 0
    
    # 1. Urgency Score (major factor, up to 100 points)
    score += recipient.urgency_score
    
    # 2. Location Bonus (significant bonus for local)
    if recipient.location_hospital_id == donor.location_hospital_id:
        score += 50  # Add 50 points for being in the same hospital
    elif logistics.get("driving") and logistics["driving"]["travel_time_minutes"] < 180:
        score += 25 # Add 25 points for being in the same city (under 3 hours drive)

    # 3. Waitlist Time Bonus (minor factor)
    days_on_waitlist = (datetime.utcnow().replace(tzinfo=None) - recipient.waitlist_since.replace(tzinfo=None)).days
    score += (days_on_waitlist / 30) # Add approx 1 point per month on waitlist
    
    return round(score)

def get_allocation_recommendation(donor, matched_recipients, logistics_data):
    """
    Takes a list of matched recipients and logistics data,
    scores them, and returns the top recommendation.
    """
    scored_candidates = []
    
    for recipient in matched_recipients:
        logistics = logistics_data.get(recipient.recipient_id)
        if not logistics:
            continue
            
        score = calculate_allocation_score(recipient, donor, logistics)
        
        scored_candidates.append({
            "recipient": recipient,
            "logistics": logistics,
            "score": score
        })
        
    if not scored_candidates:
        return None
        
    # Sort by the final score in descending order
    scored_candidates.sort(key=lambda x: x['score'], reverse=True)
    
    # Return the top candidate
    return scored_candidates[0]