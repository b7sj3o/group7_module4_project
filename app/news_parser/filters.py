import re


def matches_keywords(text: str, keywords: list[str]) -> bool:
    if not keywords:
        return True
    
    for word in keywords:
        pattern = rf"(?<!\w){re.escape(word)}"
        
        if len(word) <= 3:
            pattern += r"(?!\w)"
        if re.search(pattern, text, re.IGNORECASE):
            return True
    return False
            