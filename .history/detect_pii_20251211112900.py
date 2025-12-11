# detect_pii.py
import re

# ---------------------------------------------
# 1. Number word mappings (supports doubles)
# ---------------------------------------------
NUMBER_WORDS = {
    "zero": "0", "one": "1", "two": "2", "three": "3", "four": "4",
    "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9"
}

MULTIPLIER = {
    "double": 2,
    "triple": 3
}

def decode_number_words(text: str) -> str:
    words = text.lower().split()
    digits = []

    i = 0
    while i < len(words):
        w = words[i]

        if w in MULTIPLIER and i + 1 < len(words):
            next_word = words[i + 1]
            if next_word in NUMBER_WORDS:
                digits.append(NUMBER_WORDS[next_word] * MULTIPLIER[w])
                i += 2
                continue

        if w in NUMBER_WORDS:
            digits.append(NUMBER_WORDS[w])

        i += 1

    return "".join(digits)


# ---------------------------------------------
# 2. Obfuscated email detection
# ---------------------------------------------
def normalize_email_obfuscation(text: str) -> str:
    t = text.lower()
    replacements = {
        " at ": "@",
        "(at)": "@",
        " dot ": ".",
        "(dot)": ".",
        " underscore ": "_",
        " dash ": "-",
        " hyphen ": "-",
    }

    for k, v in replacements.items():
        t = t.replace(k, v)

    return t


# simple patterns for PII
EMAIL_RE = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b', re.I)
PHONE_RE = re.compile(r'(\+?\d{1,3}[\s-]?)?(\d{10}|\d{3}[\s-]\d{3}[\s-]\d{4}|\(\d{3}\)\s*\d{3}[\s-]\d{4})')
CARD_RE = re.compile(r'\b(?:\d[ -]*?){13,19}\b')  # naive card number (13-19 digits)
PINCODE_RE = re.compile(r'\b\d{5,6}\b')  # 5-6 digit postal codes
ADDRESS_KEYWORDS = re.compile(r'\b(flat|apartment|house|street|st\.|road|rd\.|lane|lane\.|colony|nagar|sector|district|city|village|postal|pincode|zip)\b', re.I)
URL_RE = re.compile(r'(https?:\/\/[^\s]+|www\.[^\s]+)', re.I)

def detect_personal_info(text: str) -> bool:
    """
    Detects PII including obfuscated emails and word-based phone numbers.
    """
    if not text:
        return False

    t = text.strip()

    # Normalize common obfuscated patterns:
    #   "a t", "d o t", "example dot com"
    normalized = normalize_email_obfuscation(t)

    # Convert number words → digits:
    #   "nine eight seven" → "987"
    #   "double nine" → "99"
    numeric_string = decode_number_words(t)

    # Check all useful variants
    candidates = [t, normalized, numeric_string]

    for c in candidates:
        if EMAIL_RE.search(c):
            return True
        if URL_RE.search(c):
            return True
        if PHONE_RE.search(c):
            return True
        if CARD_RE.search(c):
            return True
        
    if PINCODE_RE.search(t):
            return True
    if ADDRESS_KEYWORDS.search(t):
            return True
    # Special case: number words produce 10 digits → phone number
    if len(numeric_string) >= 10:
        return True

    return False



# ---------------------------------------------------------
# Example Usage (run: python detect_pii.py)
# ---------------------------------------------------------

if __name__ == "__main__":
    tests = [
        "My email is john@example.com",
        "Call me at 9876543210",
        " 12 MG Road, Bangalore",
        "Visit my site at https://example.com",
        "I live in sector 21",
        "This is a harmless message with no PII.",
        "Random numbers: 1234567890123",
        " seven eight nine zero one two three four five ",
        "b m at example dot com",
        "Tarakeswar , Hooghly, West Bengal - 712410",
        "You have 100 follwers",
        "one two three four five",
        "My card number is 4111 1111 1111 1111",
        "Write the word 'at' and 'dot' in your notebook",
        "I scored 89 in science and 92 in math",
        "Visit https://example.com/page",
        "Contact me at test@example.com",
        "Send package to 560034",
        "Check my profile at example dot com",
        "b m at example dot com",
        "Message me at j o h n at gmail dot com",
        "My phone is double nine triple five double two three one one",
        "Hey I am ur big fan , ive been following u since you have 1000 followers",






    ]

    print("\n🔍 PII Detection Test\n" + "-"*40)

    for t in tests:
        result = detect_personal_info(t)
        print(f"Text: {t}\nContains PII? → {result}\n")