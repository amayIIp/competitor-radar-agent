"""Content usability checks."""

KNOWN_CHALLENGE_PHRASES = [
    "pardon our interruption",
    "verify you are human",
    "unusual traffic",
    "access denied",
    "checking your browser",
    "incapsula",
    "attention required",
    "enable javascript",
]

def is_content_usable(text: str, min_length: int = 50) -> bool:
    """Check if the extracted text is likely usable and not a bot challenge."""
    if not text:
        return False
        
    cleaned = text.strip()
    if len(cleaned) < min_length:
        return False
        
    lower_text = cleaned.lower()
    for phrase in KNOWN_CHALLENGE_PHRASES:
        if phrase in lower_text:
            return False
            
    return True
