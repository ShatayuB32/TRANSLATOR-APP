"""
AI Translator Backend — Powered by Groq
Supports: text translation, conversation mode, language detection,
           file extraction (PDF/DOCX/TXT), and text-to-speech.
"""

from groq import Groq
import os
import io
import tempfile
from dotenv import load_dotenv

load_dotenv()

# ── API Configuration ────────────────────────────────────────────────────

_api_configured = False
_client = None

def configure_api_key(key: str = None):
    """Configure the Groq API key. Uses .env if no key is provided."""
    global _api_configured, _client
    api_key = key or os.getenv("GROQ_API_KEY")
    if api_key and not api_key.startswith("your_"):
        _client = Groq(api_key=api_key)
        _api_configured = True
        return True
    return False

def is_configured() -> bool:
    return _api_configured

# Auto-configure from .env on import
configure_api_key()

# ── Model Helper ─────────────────────────────────────────────────────────

MODEL = "llama-3.3-70b-versatile"

def _chat(messages: list, temperature: float = 0.3) -> str:
    """Send a chat completion request and return the response text."""
    if not _api_configured or _client is None:
        raise ValueError(
            "GROQ_API_KEY is not set. Please add your API key in the .env file."
        )
    response = _client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=temperature,
    )
    return response.choices[0].message.content.strip()

# ── Language Detection ───────────────────────────────────────────────────

def detect_language(text: str) -> str:
    """Use Groq to detect the language of the input text."""
    messages = [
        {"role": "system", "content": "You are a language detection expert. Respond with ONLY the language name in English (e.g., 'English', 'Hindi', 'Spanish'). Nothing else."},
        {"role": "user", "content": f"Identify the language of this text:\n\n{text[:500]}"}
    ]
    try:
        return _chat(messages)
    except Exception:
        return "Unknown"

# ── Text Translation ─────────────────────────────────────────────────────

def translate_text(
    text: str,
    target_language: str,
    source_language: str = "Auto Detect"
) -> str:
    """Translate text to the target language using Groq."""
    source_instruction = (
        "Detect the source language automatically."
        if source_language == "Auto Detect"
        else f"The source language is {source_language}."
    )

    system_prompt = f"""You are a world-class professional translator.
{source_instruction}
Translate the following text to {target_language}.

Rules:
- Return ONLY the translated text
- Preserve the original formatting, paragraphs, and line breaks
- Maintain the tone and style of the original
- Do NOT add any explanations, notes, or commentary
- If the text contains technical terms, translate them appropriately
- Preserve any numbers, dates, URLs, and proper nouns"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": text}
    ]
    return _chat(messages)

# ── Conversation Translation ─────────────────────────────────────────────

def translate_conversation(
    message: str,
    from_language: str,
    to_language: str,
    conversation_history: list = None
) -> str:
    """Translate a conversation message with context awareness."""
    # Build conversation context
    context = ""
    if conversation_history:
        recent = conversation_history[-6:]  # last 6 messages for context
        context = "Previous conversation for context:\n"
        for msg in recent:
            context += f"- [{msg['speaker']}] ({msg['lang']}): {msg['text']}\n"
        context += "\n"

    system_prompt = f"""You are a real-time conversation translator helping two people communicate.

{context}Translate the following message from {from_language} to {to_language}.

Rules:
- Return ONLY the translated text
- Keep the conversational tone natural and fluent
- Preserve any emotions, emphasis, or informal expressions
- Do NOT add quotes, labels, or explanations"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": message}
    ]
    return _chat(messages)

# ── File Text Extraction ─────────────────────────────────────────────────

def extract_text_from_file(uploaded_file) -> str:
    """Extract text content from PDF, DOCX, or TXT files."""
    import fitz  # PyMuPDF
    from docx import Document

    name = uploaded_file.name.lower()
    file_bytes = uploaded_file.read()

    try:
        if name.endswith(".pdf"):
            doc = fitz.open(stream=file_bytes, filetype="pdf")
            text_parts = []
            for page in doc:
                text_parts.append(page.get_text())
            doc.close()
            return "\n".join(text_parts).strip()

        elif name.endswith(".docx"):
            doc = Document(io.BytesIO(file_bytes))
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            return "\n".join(paragraphs).strip()

        elif name.endswith(".txt"):
            return file_bytes.decode("utf-8").strip()

        else:
            return ""
    except Exception as e:
        raise ValueError(f"Failed to extract text from {name}: {str(e)}")

# ── Text-to-Speech ───────────────────────────────────────────────────────

def text_to_speech(text: str, language_code: str) -> str:
    """Convert text to speech using gTTS. Returns path to temp MP3 file."""
    from gtts import gTTS

    # Truncate very long texts for TTS (gTTS has practical limits)
    tts_text = text[:5000] if len(text) > 5000 else text

    tts = gTTS(text=tts_text, lang=language_code, slow=False)
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tts.save(tmp.name)
    tmp.close()
    return tmp.name

# ── Supported Languages ─────────────────────────────────────────────────

SUPPORTED_LANGUAGES = {
    "Auto Detect": "auto",
    "English": "en",
    "Hindi": "hi",
    "Bengali": "bn",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Arabic": "ar",
    "Chinese (Simplified)": "zh-cn",
    "Chinese (Traditional)": "zh-tw",
    "Japanese": "ja",
    "Korean": "ko",
    "Portuguese": "pt",
    "Russian": "ru",
    "Italian": "it",
    "Turkish": "tr",
    "Urdu": "ur",
    "Tamil": "ta",
    "Telugu": "te",
    "Marathi": "mr",
    "Gujarati": "gu",
    "Kannada": "kn",
    "Malayalam": "ml",
    "Punjabi": "pa",
    "Thai": "th",
    "Vietnamese": "vi",
    "Dutch": "nl",
    "Polish": "pl",
    "Swedish": "sv",
    "Greek": "el",
    "Czech": "cs",
    "Romanian": "ro",
    "Hungarian": "hu",
    "Indonesian": "id",
    "Malay": "ms",
    "Filipino": "tl",
    "Ukrainian": "uk",
    "Hebrew": "iw",
    "Persian": "fa",
    "Swahili": "sw",
}

def get_language_names(include_auto: bool = True) -> list:
    """Return list of supported language names."""
    if include_auto:
        return list(SUPPORTED_LANGUAGES.keys())
    return [l for l in SUPPORTED_LANGUAGES.keys() if l != "Auto Detect"]

def get_language_code(language_name: str) -> str:
    """Get the gTTS language code for a language name."""
    return SUPPORTED_LANGUAGES.get(language_name, "en")