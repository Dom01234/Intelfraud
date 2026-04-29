import re

def refang_text(text):
    if not text:
        return text
    text = re.sub(r'\[\.\]', '.', text)
    text = re.sub(r'\(\.\)', '.', text)
    text = re.sub(r'\[dot\]', '.', text, flags=re.IGNORECASE)
    text = re.sub(r'hxxp', 'http', text, flags=re.IGNORECASE)
    return text

url_pattern = r'http[s]?://(?:[a-zA-Z0-9$-_@.&+!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'

test_texts = [
    "🔗 https://careers-globaljobs-secure[.]com/verify-payment",
    "🔗 https://job-confirmation-portal[.]net/login"
]

for text in test_texts:
    normalized = refang_text(text)
    urls = re.findall(url_pattern, normalized)
    print(f"Input: {text}")
    print(f"Normalized: {normalized}")
    print(f"Extracted URLs: {urls}")
    print("-" * 20)
