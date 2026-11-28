import re
import random
from typing import List, Dict, Any
from backend.ai_engine import generate_with_llm

# Pre-defined smart suggestion chips for each of the 12 situations
SMART_SUGGESTIONS = {
    "College / University": [
        "Sudden high fever and visited campus clinic",
        "Laptop charger burned out before submission",
        "Caught in heavy waterlogging on university road",
        "Prior family emergency out of town"
    ],
    "School": [
        "Severe stomach ache since early morning",
        "School bus route broke down at crossroads",
        "Doctor appointment for routine allergy checkup",
        "Family commitment that required travel"
    ],
    "Office / Workplace": [
        "Sudden WiFi and fiber internet blackout at home",
        "Severe migraine after late-night client call",
        "Need to attend to an urgent household plumbing leak",
        "Doctor advised rest due to food poisoning"
    ],
    "Late Arrival": [
        "Metro train halted due to technical signal issue",
        "Major traffic blockage due to VIP convoy / accident",
        "Car tyre got punctured on highway, had to wait for mechanic",
        "Unexpected elevator breakdown in building"
    ],
    "Assignment Submission": [
        "Corrupted file during final PDF export, recovering data",
        "Fell sick for two days, need 24-hour extension",
        "System crashed right before deadline, have partial drafts",
        "Awaiting survey data response from field partners"
    ],
    "Meeting": [
        "Unavoidable client escalation meeting overlapping",
        "Audio hardware and microphone driver glitching",
        "Urgent family doctor consultation scheduled",
        "Power cut and backup inverter drained"
    ],
    "Family Function": [
        "Unexpected work deadline demanded mandatory presence",
        "Flight/train delayed due to poor visibility/weather",
        "Down with viral infection, avoiding spreading germs",
        "Urgent home renovation emergency"
    ],
    "Social Gathering": [
        "Completely exhausted from back-to-back work shifts",
        "Stuck with house guest duties unexpectedly",
        "Feeling under the weather, resting to recover",
        "Vehicle broke down en route"
    ],
    "Missing an Event": [
        "Prior unavoidable professional commitment",
        "Health issues prevented long-distance travel",
        "Unforeseen urgent paperwork at government office",
        "Flight cancellation due to stormy weather"
    ],
    "Personal Commitments": [
        "Need to attend an urgent personal bank audit",
        "Taking family elder to hospital for specialized checkup",
        "Unexpected home utility maintenance issue",
        "Personal mental health recharge day"
    ],
    "Travel Problems": [
        "Connecting flight was grounded due to bad weather",
        "Interstate bus had tyre burst and waited for replacement",
        "Severe highway landslide / roadblock detour",
        "Lost train ticket and passport verification delay"
    ],
    "Other": [
        "Unexpected personal circumstance requiring immediate focus",
        "Unforeseen delay beyond my control",
        "Urgent matter requiring immediate physical presence",
        "Technical breakdown preventing planned participation"
    ]
}

def clean_input(text: str) -> str:
    """Sanitize and normalize user input."""
    if not text:
        return ""
    text = re.sub(r"\s+", " ", text).strip()
    return text.rstrip(". ")

def analyze_context(context: str) -> Dict[str, Any]:
    """
    Intelligently identifies core topic, category keywords, and urgency.
    """
    lower = context.lower()
    
    topic = "general"
    if any(w in lower for w in ["fever", "sick", "ill", "doctor", "hospital", "pain", "headache", "migraine", "stomach", "clinic", "health"]):
        topic = "health"
    elif any(w in lower for w in ["traffic", "jam", "metro", "bus", "train", "flight", "car", "tyre", "puncture", "accident", "road"]):
        topic = "transit"
    elif any(w in lower for w in ["laptop", "pc", "computer", "internet", "wifi", "power", "electricity", "crash", "corrupt", "bug"]):
        topic = "technical"
    elif any(w in lower for w in ["family", "parent", "mother", "father", "kid", "child", "sister", "brother", "relative", "guest"]):
        topic = "family"
    elif any(w in lower for w in ["deadline", "assignment", "report", "project", "exam", "paper", "presentation"]):
        topic = "academic"
    elif any(w in lower for w in ["client", "boss", "manager", "meeting", "work", "office", "shift"]):
        topic = "workplace"

    urgency = "high" if any(w in lower for w in ["urgent", "emergency", "sudden", "immediate", "severe", "critical"]) else "normal"

    return {
        "topic": topic,
        "urgency": urgency,
        "has_delay": any(w in lower for w in ["late", "delay", "behind", "minutes", "hours"]),
        "has_absence": any(w in lower for w in ["cannot make it", "won't make it", "unable", "absent", "miss", "skip"])
    }

def format_output(body: str, format_type: str, situation: str, tone: str) -> str:
    """
    Packs the generated body text into the requested medium format.
    """
    format_clean = format_type.strip().lower()

    if "email" in format_clean:
        subject_map = {
            "Professional": f"Important Update Regarding {situation}",
            "Formal": f"Notice of Inability to Attend / Delay - {situation}",
            "Casual": f"Quick update on {situation}",
            "Polite": f"Apologies & Update: {situation}",
            "Humorous": f"Slight plot twist regarding {situation}!",
            "Convincing": f"Urgent Update & Action Plan for {situation}"
        }
        subject = subject_map.get(tone, f"Update regarding {situation}")
        salutation = "Dear Team / Sir / Madam," if tone in ["Formal", "Professional"] else "Hi there,"
        signoff = "Sincerely,\n[Your Name]" if tone in ["Formal", "Professional"] else "Best regards,\n[Your Name]"
        return f"Subject: {subject}\n\n{salutation}\n\n{body}\n\n{signoff}"

    elif "formal letter" in format_clean:
        return (
            f"Date: [Current Date]\n"
            f"To,\n"
            f"The Respected Authority / Concerned Person\n"
            f"[Organization / Institution Name]\n\n"
            f"Subject: Formal statement concerning {situation}\n\n"
            f"Respected Sir / Madam,\n\n"
            f"{body}\n\n"
            f"Thanking you in anticipation of your kind understanding.\n\n"
            f"Yours faithfully,\n[Your Full Name]"
        )

    elif "whatsapp" in format_clean:
        # WhatsApp message styling
        header = "📌 *Quick Update:*" if tone in ["Professional", "Formal"] else "Hey! 👋"
        return f"{header}\n{body}\n\n_Thanks for understanding!_"

    elif "short text message" in format_clean:
        # SMS format - clean and concise
        return f"[Update] {body}"

    elif "face-to-face" in format_clean:
        # Conversational script with speech tips
        return (
            f"🗣️ (Speak in a calm, confident, and polite tone):\n"
            f"\"{body}\"\n\n"
            f"💡 Tip: Maintain gentle eye contact and offer the next step proactively."
        )

    return body

def apply_strength_and_length(text: str, length: str, strength: str, context: str, situation: str) -> str:
    """Adjusts verbosity and depth based on length and strength selectors."""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]

    if length == "Very Short":
        return sentences[0] if sentences else text

    if length == "Short":
        if len(sentences) >= 2:
            return " ".join(sentences[:2])
        return text

    if length == "Detailed":
        extra_detail = ""
        if strength == "Detailed":
            extra_detail = (
                f" To ensure this does not impact overall progress, I have already documented the necessary points "
                f"and will dedicate extra hours as soon as this is resolved. I am actively tracking the situation "
                f"and will provide another status update shortly."
            )
        else:
            extra_detail = (
                f" I truly appreciate your patience while I navigate this matter and will make sure all pending "
                f"deliverables or caught-up discussions are handled seamlessly."
            )
        return text + extra_detail

    # Medium default
    if strength == "Detailed" and len(sentences) < 3:
        text += " I will keep you posted the moment there is any further development."
    return text

def generate_offline_variations(situation: str, context: str, tone: str, language: str, length: str, format_type: str, strength: str) -> List[Dict[str, str]]:
    """
    Intelligent rule-based offline generation engine.
    Constructs 3 distinct, contextually grounded, natural variations.
    """
    ctx = clean_input(context)
    analysis = analyze_context(ctx)
    subj = situation.lower()

    # Base linguistic components according to language
    if language == "Hindi":
        # Hindi variations
        v1_text = (
            f"मैं आपको बताना चाहता हूँ कि {ctx}। इस कारण से {subj} के संदर्भ में मुझे थोड़ा समय या छूट चाहिए। "
            f"मेरी पूरी कोशिश रहेगी कि मैं इसे जल्द से जल्द संभाल लूँ। असुविधा के लिए क्षमा चाहता हूँ।"
        )
        v2_text = (
            f"आदरपूर्वक सूचित करना चाहता हूँ कि अप्रत्याशित कारणों से {ctx} की स्थिति उत्पन्न हो गई है। "
            f"इसके चलते {subj} में व्यवधान आ रहा है। आपके सहयोग और समझ के लिए मैं अत्यंत आभारी रहूँगा। "
            f"मैं स्थिति सामान्य होते ही तुरंत आगे की कार्यवाही करूँगा।"
        )
        v3_text = (
            f"उम्मीद है आप समझ पाएंगे कि अभी {ctx} की वजह से परिस्थितियाँ थोड़ी कठिन हो गई हैं। "
            f"मैं इस पर लगातार नज़र रखे हुए हूँ ताकि {subj} पर ज़्यादा असर न पड़े। आपके धैर्य के लिए बहुत-बहुत धन्यवाद!"
        )

        labels = [
            {"label": "Simple & Natural", "badge": "Natural Hindi"},
            {"label": "Professional & Polite", "badge": "Formal Hindi"},
            {"label": "Creative & Friendly", "badge": "Warm Hindi"}
        ]

    elif language == "Hinglish":
        # Hinglish variations
        v1_text = (
            f"Actually {ctx}. Iss wajah se {subj} ko time par manage karna thoda tough ho raha hai. "
            f"Main poori koshish kar raha hoon ki jald se jald sab normalise ho jaye. Sorry for the trouble."
        )
        v2_text = (
            f"Main aapko pehle hi inform karna chahta tha ki {ctx}. "
            f"Iss unexpected delay ki wajah se {subj} affect ho sakta hai. "
            f"Aapki understanding aur patience ke liye thank you so much. Main continuously update karta rahunga."
        )
        v3_text = (
            f"Hey, just wanted to keep you in the loop ki abhi {ctx}. "
            f"Thoda tricky situation hai but I am handling it on priority so that {subj} smoothly wrap up ho sake. "
            f"Thanks a lot for bearing with me!"
        )

        labels = [
            {"label": "Simple & Natural", "badge": "Everyday Hinglish"},
            {"label": "Professional & Polite", "badge": "Polite Hinglish"},
            {"label": "Creative & Friendly", "badge": "Friendly Hinglish"}
        ]

    else: # English (Default)
        # Variation 1: Simple & Natural (Direct, honest, everyday)
        if tone == "Humorous":
            v1_text = (
                f"Life decided to throw a curveball today: {ctx}. "
                f"Because of this, I need a little breathing room regarding {subj}. "
                f"I promise I'm actively working on getting everything back on track right now!"
            )
        elif tone in ["Casual", "Friendly"]:
            v1_text = (
                f"Hey, just wanted to let you know that {ctx}. "
                f"It's making it a bit tricky for me to handle {subj} right on time. "
                f"I'm on it and will catch up as soon as humanly possible. Thanks for understanding!"
            )
        elif tone in ["Formal", "Professional"]:
            v1_text = (
                f"Please be advised that due to unforeseen circumstances—specifically, {ctx}—I am currently delayed "
                f"in managing {subj}. I will keep you informed and ensure all responsibilities are fulfilled promptly."
            )
        else:
            v1_text = (
                f"I am writing to let you know that {ctx}. "
                f"This has directly affected my ability to attend to {subj} as planned. "
                f"I apologize for the short notice and appreciate your patience."
            )

        # Variation 2: Professional & Polite (Diplomatic, highly courteous, solution-oriented)
        if tone == "Humorous":
            v2_text = (
                f"In what can only be described as textbook bad timing, {ctx}. "
                f"While I would much rather be focusing on {subj}, I am temporarily attending to this matter. "
                f"I sincerely appreciate your patience and will reconnect the moment the coast is clear."
            )
        elif tone in ["Formal", "Professional", "Convincing"]:
            v2_text = (
                f"I am reaching out to provide advance notice that due to {ctx}, "
                f"I will be unable to proceed with {subj} at the scheduled time. "
                f"I have already planned contingencies to minimize disruption and will follow up immediately with next steps. "
                f"Thank you for your gracious understanding."
            )
        else:
            v2_text = (
                f"I regret to inform you that an unexpected situation has arisen: {ctx}. "
                f"Consequently, I may need some flexibility concerning {subj}. "
                f"I truly value your time and will ensure this is resolved at the earliest opportunity."
            )

        # Variation 3: Creative & Friendly (Empathetic, reassuring, collaborative)
        if tone == "Creative":
            v2_text_creative = (
                f"Navigating a bit of an unexpected whirlwind right now—{ctx}. "
                f"As much as I wanted {subj} to run like clockwork, I need to pause briefly to address this. "
                f"Rest assured, I am taking steps to wrap this up smoothly and will update you shortly."
            )
            v3_text = v2_text_creative
        elif tone == "Convincing":
            v3_text = (
                f"I want to be completely upfront with you: {ctx}. "
                f"To handle {subj} with the focus and quality it deserves, I need a brief window to resolve this matter. "
                f"I will deliver complete results without compromising standards the moment this is settled."
            )
        elif tone == "Short and Simple":
            v3_text = f"Due to {ctx}, I am delayed with {subj}. Working to resolve this ASAP. Thank you for your patience."
        else:
            v3_text = (
                f"I hope you are doing well. I wanted to check in because {ctx}, "
                f"which is temporarily slowing down my schedule regarding {subj}. "
                f"Everything is under control, and I'll be back at full speed very soon. Warm thanks for your support!"
            )

        labels = [
            {"label": "Simple & Natural", "badge": "Honest & Direct"},
            {"label": "Professional & Polite", "badge": "Diplomatic & Courteous"},
            {"label": "Creative & Friendly", "badge": "Engaging & Warm"}
        ]

    # Apply length and strength constraints
    v1_final = apply_strength_and_length(v1_text, length, strength, ctx, situation)
    v2_final = apply_strength_and_length(v2_text, length, strength, ctx, situation)
    v3_final = apply_strength_and_length(v3_text, length, strength, ctx, situation)

    # Wrap into the selected Output Format
    v1_formatted = format_output(v1_final, format_type, situation, tone)
    v2_formatted = format_output(v2_final, format_type, situation, tone)
    v3_formatted = format_output(v3_final, format_type, situation, tone)

    return [
        {"label": labels[0]["label"], "badge": labels[0]["badge"], "text": v1_formatted},
        {"label": labels[1]["label"], "badge": labels[1]["badge"], "text": v2_formatted},
        {"label": labels[2]["label"], "badge": labels[2]["badge"], "text": v3_formatted}
    ]

def generate_responses(situation: str, context: str, tone: str = "Polite", language: str = "English",
                       length: str = "Medium", format_type: str = "WhatsApp Message", strength: str = "Balanced") -> Dict[str, Any]:
    """
    Main entry point for excuse generation.
    Tries LLM (if configured) -> Falls back seamlessly to offline intelligence engine.
    """
    situation = situation or "Other"
    context = clean_input(context)
    tone = tone or "Polite"
    language = language or "English"
    length = length or "Medium"
    format_type = format_type or "WhatsApp Message"
    strength = strength or "Balanced"

    engine_used = "Offline Intelligence Engine"

    # Attempt LLM generation first if key exists
    llm_results = generate_with_llm(situation, context, tone, language, length, format_type, strength)
    if llm_results and len(llm_results) == 3:
        engine_used = "ExcuseIQ AI Hybrid (Gemini LLM)"
        results = llm_results
    else:
        results = generate_offline_variations(situation, context, tone, language, length, format_type, strength)

    return {
        "engine_used": engine_used,
        "situation": situation,
        "tone": tone,
        "language": language,
        "length": length,
        "format_type": format_type,
        "strength": strength,
        "variations": results
    }

def transform_tone(text: str, target_tone: str) -> str:
    """
    AI Tone Transformer: Modifies an existing generated response into a new tone.
    """
    if not text:
        return ""
    
    clean_txt = clean_input(text)
    target = target_tone.strip().title()

    # If it is formatted with Subject: or headers, preserve headers
    has_subject = "Subject:" in clean_txt
    header_part = ""
    body_part = clean_txt
    if has_subject and "\n\n" in clean_txt:
        parts = clean_txt.split("\n\n", 1)
        header_part = parts[0] + "\n\n"
        body_part = parts[1]

    if target in ["Formal", "Professional"]:
        body_part = re.sub(r"(?i)\bhey|hi\b", "Dear Sir/Madam,", body_part)
        body_part = re.sub(r"(?i)\bthanks a lot|thanks!\b", "Thank you for your consideration.", body_part)
        body_part = f"I am writing to respectfully inform you of the following situation: {body_part}"
    elif target in ["Casual", "Friendly"]:
        body_part = re.sub(r"(?i)\bI regret to inform you that\b", "Just wanted to let you know that", body_part)
        body_part = re.sub(r"(?i)\bRespectfully,\b", "Cheers,", body_part)
        body_part = f"Hey! {body_part} Thanks so much for bearing with me!"
    elif target == "Humorous":
        body_part = f"{body_part} On the bright side, I promise the universe isn't always testing me quite this hard!"
    elif target == "Convincing":
        body_part = f"I assure you that this matter has my immediate attention. {body_part} I have already set steps in motion to guarantee that there will be no lingering disruption."
    elif target == "Short And Simple" or target == "Short":
        first_sentence = re.split(r"(?<=[.!?])\s+", body_part)[0]
        body_part = f"{first_sentence} Apologies for the delay and thank you for understanding."

    return header_part + body_part
