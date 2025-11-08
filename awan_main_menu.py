import requests

# Dummy patient database - In production, this would be fetched from a real database
PATIENT_DATABASE = {
    "201151222506": {
        "name": "سمير سعد",
        "name_en": "samir saad",
        "patient_id": "AWN_PAT_001",
        "next_appointment": {
            "appointment_id": "AWN20251110001",
            "doctor": "د.سليمان الخضاري",
            "doctor_en": "Dr. Sulaiman Al-Khodari",
            "date": "10-11-2025",
            "time": "3:00 PM"
        },
    },
    "201033505065": {
        "name": "عبدالوهاب الغندور",
        "name_en": "Abdulwahab Elghandour",
        "patient_id": "AWN_PAT_002",
        "next_appointment": {
            "appointment_id": "AWN20251111002",
            "doctor": "د.علي التجلي",
            "doctor_en": "Dr. Ali Al-Tajalli",
            "date": "11-11-2025",
            "time": "11:00 AM"
        }
    },
    "201030240733": {
        "name": "امير هشام",
        "name_en": "Amer Hesham",
        "patient_id": "AWN_PAT_003",
        "next_appointment": None
    },
    "96566756452": {
        "name": "محمد خليفة",
        "name_en": "mohammed khalifa",
        "patient_id": "AWN_PAT_003",
        "next_appointment": None
    }
}

def get_patient_data(phone_number: str) -> dict:
    """
    Retrieve patient data from the database.
    
    Args:
        phone_number: Patient's phone number
        
    Returns:
        dict: Patient data or None if not found
    """
    return PATIENT_DATABASE.get(phone_number, None)

def main(phone_number: str, language: str = "english") -> dict:
    """
    Checks for a patient. If found, returns their data. If not, sends a welcome message.

    Args:
        phone_number: The recipient's phone number.
        language: Selected language ("english" or "arabic").

    Returns:
        A dictionary with two keys:
        - "result": The WhatsApp API response (for new patients) or None (for existing patients).
        - "patient_data": The patient's data (for existing patients) or None (for new patients).
    """
    # Get patient data
    patient_data = get_patient_data(phone_number)

    # If patient exists, return their data immediately without calling WhatsApp API
    if patient_data:
        print("Patient found. Returning data.")
        return {
            "result": None,
            "patient_data": patient_data
        }

    # --- If patient does NOT exist, proceed with sending a WhatsApp message ---

    # WhatsApp API endpoint
    url = "https://graph.facebook.com/v19.0/358836847319255/messages"

    # Authorization header with your token
    headers = {
        "Authorization": "Bearer EAARDzuZBCyVoBPVI8FmzGxEQQUF8TgJxCDkeR91NP9ApOt04NX5fOEySR35tOZAi9DePoXWG25dm2tzWZB5SiBzcgRPDfwhUaYkXqvTFeyjp1OdFWBEJAZBSxCaHyTXxLDOxmmPWHId3rSuWKgwwd4DhrViZCcIK9RT5msim1fV2WPKzM1zq2B2GbQtjB5wZDZD",
        "Content-Type": "application/json"
    }
    
    # New patient: Send an interactive menu
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": phone_number,
        "type": "interactive"
    }

    if language.lower() == "arabic":
        header_text = "⚕️ عيادة أوان - لخدمات الصحة النفسية"
        footer_text = "أوان كلينك - نرعاكم بكل اهتمام"
        greeting = "أهلاً بك في عيادة أوان! 🇰🇼"
        body_text = f"{greeting}\nيرجى اختيار نوع الجلسة المطلوبة."
        buttons = [
            {"type": "reply", "reply": {"id": "talk_therapy", "title": "علاج حواري"}},
            {"type": "reply", "reply": {"id": "medication_therapy", "title": "علاج دوائي"}}
        ]
    else: # English
        header_text = "⚕️ Awan Clinic - Mental Health Services"
        footer_text = "Awan Clinic - We care for you"
        greeting = "Welcome to Awan Clinic! 🇰🇼"
        body_text = f"{greeting}\nPlease select the type of session required."
        buttons = [
            {"type": "reply", "reply": {"id": "talk_therapy", "title": "Talk Therapy"}},
            {"type": "reply", "reply": {"id": "medication_therapy", "title": "Medication Therapy"}}
        ]

    payload["interactive"] = {
        "type": "button",
        "header": {"type": "text", "text": header_text},
        "body": {"text": body_text},
        "footer": {"text": footer_text},
        "action": {"buttons": buttons}
    }

    # Send the request
    print("New patient. Sending interactive menu...")
    response = requests.post(url, headers=headers, json=payload)

    print("Status Code:", response.status_code)

    try:
        result = response.json()
        print("Response JSON:", result)
    except ValueError:
        result = {"error": "Invalid JSON response", "raw": response.text}
        print("Raw response:", response.text)

    return {
        "result": result,
        "patient_data": None  # No data for new patients
    }
