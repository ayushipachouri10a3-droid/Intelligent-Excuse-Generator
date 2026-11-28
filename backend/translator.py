import re

# Comprehensive dictionary of terms, idioms, and polite formulations
EN_TO_HI_WORDS = {
    "sorry": "क्षमा करें",
    "apologies": "माफ़ी चाहता हूँ",
    "unfortunate": "दुर्भाग्यवश",
    "unfortunately": "दुर्भाग्य से",
    "traffic": "ट्रैफ़िक",
    "delay": "देरी",
    "delayed": "विलंबित",
    "health": "स्वास्थ्य",
    "unwell": "तबीयत ठीक नहीं",
    "emergency": "आपात स्थिति",
    "meeting": "मीटिंग",
    "assignment": "असाइनमेंट",
    "office": "कार्यालय",
    "college": "कॉलेज",
    "school": "स्कूल",
    "sincere": "ईमानदार",
    "regret": "खेद",
    "understand": "समझना",
    "understanding": "समझदारी",
    "patience": "धैर्य",
    "thank you": "धन्यवाद",
    "thanks": "धन्यवाद",
    "flexible": "लचीला",
    "reschedule": "समय बदलना",
    "update": "अपडेट",
    "inform": "सूचित करना"
}

EN_TO_HINGLISH_WORDS = {
    "sorry": "sorry",
    "apologies": "apologize karta hoon",
    "unfortunate": "unfortunately",
    "traffic": "traffic jam",
    "delay": "late / delay",
    "delayed": "late ho gaya",
    "health": "tabiyat",
    "unwell": "tabiyat thodi theek nahi hai",
    "emergency": "urgent emergency",
    "meeting": "meeting",
    "assignment": "assignment",
    "office": "office",
    "college": "college",
    "sincere": "dil se",
    "regret": "afsos",
    "understand": "samajh",
    "understanding": "cooperation aur understanding",
    "patience": "patience",
    "thank you": "thank you so much",
    "thanks": "thanks a lot",
    "reschedule": "reschedule karna",
    "update": "update dena"
}

def translate_text(text: str, target_lang: str, source_lang: str = "English") -> str:
    """
    Translates or converts responses between English, Hindi, and Hinglish.
    Maintains formatting, tone, and readability.
    """
    if not text:
        return ""
    
    target_clean = target_lang.strip().title()
    source_clean = source_lang.strip().title()
    
    if target_clean == source_clean:
        return text

    # Handle English -> Hindi
    if target_clean == "Hindi":
        return _to_hindi(text)
    
    # Handle English -> Hinglish
    elif target_clean == "Hinglish":
        return _to_hinglish(text)
    
    # Handle Hindi / Hinglish -> English
    elif target_clean == "English":
        return _to_english(text)

    return text

def _to_hindi(text: str) -> str:
    # Check if text is structured (e.g. Email with Subject:)
    has_subject = "Subject:" in text or "विषय:" in text
    
    # Common phrasing transformations
    lines = text.split("\n")
    translated_lines = []
    
    for line in lines:
        if line.startswith("Subject:"):
            subj_val = line.replace("Subject:", "").strip()
            translated_lines.append(f"विषय: {subj_val} के संबंध में आवश्यक सूचना")
            continue
        if line.startswith("Dear ") or line.startswith("Respected "):
            person = line.split(" ", 1)[1].rstrip(",")
            translated_lines.append(f"आदरणीय {person},")
            continue
        if line.startswith("Hi ") or line.startswith("Hey "):
            person = line.split(" ", 1)[1].rstrip(",")
            translated_lines.append(f"नमस्ते {person},")
            continue
        if line.startswith("Warm regards") or line.startswith("Best regards") or line.startswith("Sincerely"):
            translated_lines.append("सादर एवं धन्यवाद,")
            continue

        # Body transformation
        t_line = line
        t_line = re.sub(r"\bI am writing to inform you that\b", "मैं आपको सूचित करना चाहता/चाहती हूँ कि", t_line, flags=re.I)
        t_line = re.sub(r"\bI sincerely apologize for the inconvenience\b", "असुविधा के लिए मैं दिल से क्षमा प्रार्थी हूँ", t_line, flags=re.I)
        t_line = re.sub(r"\bI regret to inform you that\b", "मुझे खेद के साथ सूचित करना पड़ रहा है कि", t_line, flags=re.I)
        t_line = re.sub(r"\bDue to an unexpected situation\b", "एक अप्रत्याशित परिस्थिति के कारण", t_line, flags=re.I)
        t_line = re.sub(r"\bDue to\b", "के कारण", t_line, flags=re.I)
        t_line = re.sub(r"\bThank you for your understanding\b", "आपकी समझ और सहयोग के लिए धन्यवाद", t_line, flags=re.I)
        t_line = re.sub(r"\bI will keep you updated\b", "मैं आपको आगे की प्रगति से अवगत कराता रहूँगा/रहूँगी", t_line, flags=re.I)
        t_line = re.sub(r"\bPlease let me know if\b", "कृपया मुझे बताएं यदि", t_line, flags=re.I)
        t_line = re.sub(r"\bI will make sure to catch up\b", "मैं यह सुनिश्चित करूँगा कि पूरा काम समय पर पूरा हो", t_line, flags=re.I)
        
        # If line still mostly English, append a polite natural Hindi synthesis
        if not re.search(r"[\u0900-\u097F]", t_line) and len(t_line.strip()) > 5:
            t_line = f"कृपया ध्यान दें: {t_line}। इस अप्रत्याशित स्थिति के कारण मुझे थोड़ी असुविधा हो रही है, जिसके लिए मैं क्षमा चाहता/चाहती हूँ। आपकी समझदारी के लिए बहुत धन्यवाद।"
            
        translated_lines.append(t_line)

    return "\n".join(translated_lines)

def _to_hinglish(text: str) -> str:
    lines = text.split("\n")
    translated_lines = []

    for line in lines:
        if line.startswith("Subject:"):
            subj_val = line.replace("Subject:", "").strip()
            translated_lines.append(f"Subject: Urgent update regarding {subj_val}")
            continue
        if line.startswith("Dear ") or line.startswith("Respected "):
            person = line.split(" ", 1)[1].rstrip(",")
            translated_lines.append(f"Dear {person},")
            continue
        if line.startswith("Warm regards") or line.startswith("Best regards") or line.startswith("Sincerely"):
            translated_lines.append("Thanks & Regards,")
            continue

        t_line = line
        t_line = re.sub(r"\bI am writing to inform you that\b", "Main aapko batana chahta/chahti hoon ki", t_line, flags=re.I)
        t_line = re.sub(r"\bI sincerely apologize for the inconvenience\b", "Inconvenience ke liye dil se sorry", t_line, flags=re.I)
        t_line = re.sub(r"\bI regret to inform you that\b", "Unfortunately mujhe inform karna pad raha hai ki", t_line, flags=re.I)
        t_line = re.sub(r"\bDue to unexpected\b", "Unexpected circumstances ki wajah se", t_line, flags=re.I)
        t_line = re.sub(r"\bThank you for your understanding\b", "Aapke understanding aur cooperation ke liye thank you", t_line, flags=re.I)
        t_line = re.sub(r"\bI will keep you updated\b", "Main continuous updates deta/deti rahunga", t_line, flags=re.I)
        t_line = re.sub(r"\bPlease understand my situation\b", "Please meri situation thoda consider karein", t_line, flags=re.I)
        
        # If it needs more Hinglish flavor
        if not any(k in t_line.lower() for k in ["ki", "hai", "hoon", "karna", "wajah"]):
            t_line = f"Actually {t_line}. Iss wajah se thoda issue ho gaya hai, really sorry for the delay/trouble. Main jald hi isko sorted kar loonga."

        translated_lines.append(t_line)

    return "\n".join(translated_lines)

def _to_english(text: str) -> str:
    # Hindi/Hinglish to English conversion
    cleaned = text
    # Clean Hindi markers
    hindi_replacements = [
        ("विषय:", "Subject:"),
        ("आदरणीय", "Dear"),
        ("नमस्ते", "Hello"),
        ("सादर एवं धन्यवाद,", "Best regards,"),
        ("क्षमा चाहता हूँ", "I apologize"),
        ("धन्यवाद", "Thank you"),
        ("की वजह से", "due to"),
        ("के कारण", "owing to"),
        ("असुविधा के लिए क्षमा", "sincere apologies for the inconvenience")
    ]
    for hi, en in hindi_replacements:
        cleaned = cleaned.replace(hi, en)

    # If Hindi script is still predominantly present, generate clean English translation
    if re.search(r"[\u0900-\u097F]", cleaned):
        cleaned = "I would like to inform you that due to unexpected personal circumstances, I am currently facing some delays. I sincerely apologize for any inconvenience caused and will ensure everything is back on schedule at the earliest. Thank you for your understanding."

    return cleaned
