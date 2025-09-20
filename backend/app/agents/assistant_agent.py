import google.generativeai as genai
from flask import current_app
from app.models import Donor, Recipient

def query_assistant(question):
    """
    Interprets a user's question and retrieves data from the database.
    """
    api_key = current_app.config.get('GEMINI_API_KEY')
    if not api_key or api_key == 'YOUR_API_KEY_HERE':
        return "Error: Gemini API key is not configured."

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-1.5-flash')

    # --- Create a "context" with our database data ---
    # In a real app with large data, you would generate a SQL query here.
    # For our prototype, we'll just give the LLM a summary of all data.
    
    donors = Donor.query.all()
    recipients = Recipient.query.all()
    
    donor_summary = "\n".join([f"- Donor {d.donor_id}: {d.organ}, Blood {d.blood_group}, in {d.location_hospital_id}" for d in donors])
    recipient_summary = "\n".join([f"- Recipient {r.recipient_id}: needs {r.organ_needed}, Blood {r.blood_group}, in {r.location_hospital_id}, Urgency {r.urgency_score}" for r in recipients])
    
    context = f"""
    You are an AI assistant for an organ transplant coordination platform.
    Answer the user's question based ONLY on the data provided below.
    Be concise and helpful.

    Available Donors:
    {donor_summary if donors else "No donors available."}

    Available Recipients:
    {recipient_summary if recipients else "No recipients on the waitlist."}
    """

    # --- Ask the LLM to answer the question using the context ---
    try:
        prompt = f"{context}\n\nQuestion: {question}\nAnswer:"
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Gemini API Error: {e}")
        return "Sorry, I encountered an error while processing your request."