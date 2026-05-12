import re
import json

def clean_repeated_string(text):
    if not text:
        return ""
    # Split by spaces and find if there are repetitions of sequences
    words = text.split()
    if not words:
        return ""
    
    # Simple check for immediate repetition: "Name Name Name"
    unique_words = []
    for word in words:
        if not unique_words or word != unique_words[-1]:
            unique_words.append(word)
    
    new_text = " ".join(unique_words)
    
    # Check for sequence repetition: "Word1 Word2 Word1 Word2"
    # This is harder, but a common case is "Company Name Company Name"
    # Let's try to detect if the string can be split in half and be the same
    mid = len(new_text) // 2
    if len(new_text) > 4 and new_text[:mid].strip() == new_text[mid:].strip():
        return new_text[:mid].strip()
        
    return new_text

def clean_email(email):
    if not email:
        return ""
    # Remove the "20" prefix if it looks like an artefact (e.g. "20email@domain.com")
    # But only if it's strictly "20" followed by a valid email char that isn't a digit?
    # Actually, looking at the sample "20cliente@promarked.com", "20contacto@kumosof.co"
    # It seems "20" is a hex code for space (0x20) that got prepended?
    if email.startswith("20") and len(email) > 5 and "@" in email:
        # Check if after 20 there's a valid email start
        email = email[2:]
    
    email = email.strip().lower()
    
    # Basic email validation regex
    if re.match(r"[^@]+@[^@]+\.[^@]+", email):
        # Filter out obvious bad domains or file extensions
        if any(email.endswith(ext) for ext in [".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip"]):
            return ""
        return email
    return ""

def clean_phone(phone):
    if not phone:
        return ""
    # Remove non-numeric characters except '+'
    # Actually, let's just keep digits and spaces/pluses and then de-duplicate
    # Sample: "+57 300 5977750 +57 300 5977750"
    parts = phone.split()
    unique_parts = []
    seen = set()
    for p in parts:
        clean_p = re.sub(r"[^\d+]", "", p)
        if clean_p and clean_p not in seen:
            unique_parts.append(p) # Keep original formatting for now
            seen.add(clean_p)
    
    return " ".join(unique_parts)

def fix_json_artefacts(text):
    if not text:
        return ""
    # Detect things like {"borough":"" or "street":""
    if '{"' in text or '":""' in text:
        try:
            # Try to see if it's a partial JSON string
            # Common pattern: {"borough":""
            match = re.search(r'"([^"]+)":""', text)
            if match:
                # It's an empty JSON key, effectively should be empty string for the column
                return ""
        except:
            pass
    return text

def normalize_country(country):
    if not country:
        return "N/D"
    country = country.strip()
    # Simple mapping for common issues
    mapping = {
        "AR": "Argentina",
        "ES": "España",
        "CO": "Colombia",
        "MX": "México",
        "US": "EE.UU.",
        "FR": "Francia",
    }
    return mapping.get(country.upper(), country)
