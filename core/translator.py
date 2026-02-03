from deep_translator import GoogleTranslator

# List of popular languages to prioritize
POPULAR_LANGUAGES = [
    "english", "spanish", "french", "german", "chinese (simplified)", 
    "japanese", "russian", "portuguese", "italian", "korean", 
    "arabic", "hindi"
]

def get_supported_languages():
    """Returns a list of supported languages, sorted by popularity."""
    try:
        languages = GoogleTranslator().get_supported_languages()
        
        # Sort: Popular ones first (in order), then the rest alphabetically
        sorted_langs = []
        
        # Add popular ones if they exist in the supported list
        for lang in POPULAR_LANGUAGES:
            if lang in languages:
                sorted_langs.append(lang)
                
        # Add the rest
        remaining = [lang for lang in languages if lang not in sorted_langs]
        remaining.sort()
        
        return sorted_langs + remaining
    except Exception:
        return ["english"]

def translate_text(text, target_lang="english"):
    """Translates text to the target language."""
    try:
        if not text:
            return ""
        return GoogleTranslator(source='auto', target=target_lang).translate(text)
    except Exception as e:
        print(f"Translation Error: {e}")
        return f"Error: {e}"
