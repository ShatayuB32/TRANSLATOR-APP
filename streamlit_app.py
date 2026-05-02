import streamlit as st
from dotenv import load_dotenv
from translator import (
    is_configured, translate_text, translate_conversation,
    detect_language, extract_text_from_file, text_to_speech,
    get_language_names, get_language_code, SUPPORTED_LANGUAGES
)

try:
    import speech_recognition as sr
    VOICE_AVAILABLE = True
except ImportError:
    VOICE_AVAILABLE = False

load_dotenv()

# ── Page Config ──────────────────────────────────────────────────────────
st.set_page_config(page_title="AI Translator", page_icon="🌐", layout="wide")

# ── Premium CSS Theme ────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

/* Global */
.stApp {
    font-family: 'Inter', sans-serif;
}
.main .block-container {
    padding-top: 2rem;
    max-width: 1200px;
}

/* Header */
.app-header {
    text-align: center;
    padding: 2rem 0 1rem;
}
.app-header h1 {
    font-size: 2.8rem;
    font-weight: 700;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.3rem;
}
.app-header p {
    color: #94a3b8;
    font-size: 1.05rem;
    font-weight: 400;
}

/* Glass Cards */
.glass-card {
    background: rgba(255,255,255,0.03);
    backdrop-filter: blur(20px);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    box-shadow: 0 8px 32px rgba(0,0,0,0.12);
}

/* Result Box */
.result-box {
    background: linear-gradient(135deg, rgba(102,126,234,0.08), rgba(118,75,162,0.08));
    border: 1px solid rgba(102,126,234,0.2);
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    font-size: 1.05rem;
    line-height: 1.8;
    min-height: 120px;
    margin: 0.8rem 0;
    color: inherit;
    white-space: pre-wrap;
}

/* Language Badge */
.lang-badge {
    display: inline-block;
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: white;
    padding: 4px 14px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.5px;
    margin-bottom: 8px;
}

/* Detected Badge */
.detected-badge {
    display: inline-block;
    background: linear-gradient(135deg, #10b981, #059669);
    color: white;
    padding: 4px 14px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
    margin-bottom: 8px;
    margin-left: 6px;
}

/* Conversation Bubbles */
.chat-bubble-a {
    background: linear-gradient(135deg, #667eea20, #667eea10);
    border: 1px solid #667eea30;
    border-radius: 16px 16px 16px 4px;
    padding: 1rem 1.2rem;
    margin: 0.5rem 0;
    max-width: 90%;
}
.chat-bubble-b {
    background: linear-gradient(135deg, #764ba220, #764ba210);
    border: 1px solid #764ba230;
    border-radius: 16px 16px 4px 16px;
    padding: 1rem 1.2rem;
    margin: 0.5rem 0;
    max-width: 90%;
    margin-left: auto;
}
.chat-speaker {
    font-size: 0.75rem;
    font-weight: 600;
    color: #667eea;
    margin-bottom: 4px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}
.chat-speaker-b {
    color: #764ba2;
    text-align: right;
}
.chat-original {
    font-size: 0.95rem;
    line-height: 1.5;
}
.chat-translated {
    font-size: 0.85rem;
    color: #94a3b8;
    margin-top: 4px;
    font-style: italic;
}

/* Stats Row */
.stats-row {
    display: flex;
    gap: 1rem;
    margin: 1rem 0;
}
.stat-chip {
    background: rgba(102,126,234,0.1);
    border: 1px solid rgba(102,126,234,0.15);
    border-radius: 10px;
    padding: 0.5rem 1rem;
    font-size: 0.85rem;
    color: #667eea;
    font-weight: 500;
}

/* History Item */
.history-item {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 10px;
    padding: 0.7rem;
    margin-bottom: 0.5rem;
    font-size: 0.8rem;
}
.history-from { color: #94a3b8; }
.history-to { color: #667eea; }

/* Button Styling */
.stButton>button {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 600;
    padding: 0.6rem 1.5rem;
    font-size: 0.95rem;
    transition: all 0.3s ease;
    width: 100%;
}
.stButton>button:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 20px rgba(102,126,234,0.4);
}

/* Tab Styling */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    justify-content: center;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 10px;
    padding: 10px 24px;
    font-weight: 500;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
}
section[data-testid="stSidebar"] .stMarkdown { color: #e2e8f0; }

/* File Uploader */
.stFileUploader > div {
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)

# ── Sidebar ──────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    st.markdown("---")

    # Language Selection
    st.markdown("### 🌍 Languages")
    source_lang = st.selectbox("Source Language", get_language_names(include_auto=True), index=0)
    target_lang = st.selectbox("Target Language", get_language_names(include_auto=False), index=0)

    st.markdown("---")

    # Options
    st.markdown("### 🎛️ Options")
    speak_output = st.checkbox("🔊 Speak translated text", value=True)
    auto_detect_badge = st.checkbox("🏷️ Show detected language", value=True)

    st.markdown("---")

    # Translation History
    st.markdown("### 📜 History")
    if "history" not in st.session_state:
        st.session_state.history = []

    if st.session_state.history:
        for h in reversed(st.session_state.history[-8:]):
            st.markdown(
                f"<div class='history-item'>"
                f"<div class='history-from'>📥 {h['from'][:40]}{'...' if len(h['from'])>40 else ''}</div>"
                f"<div class='history-to'>📤 {h['to'][:40]}{'...' if len(h['to'])>40 else ''}</div>"
                f"</div>",
                unsafe_allow_html=True
            )
        if st.button("🗑️ Clear History", key="clear_hist"):
            st.session_state.history = []
            st.rerun()
    else:
        st.caption("No translations yet")

# ── Header ───────────────────────────────────────────────────────────────
st.markdown("""
<div class="app-header">
    <h1>🌐 AI Translator</h1>
</div>
""", unsafe_allow_html=True)

# ── Helper: Render Translation Result ────────────────────────────────────
def render_result(original_text, translated_text, tgt_lang):
    """Display translation result with badges, audio, and download."""
    # Detected language badge
    if auto_detect_badge and source_lang == "Auto Detect":
        detected = detect_language(original_text)
        st.markdown(f"<span class='detected-badge'>Detected: {detected}</span>", unsafe_allow_html=True)

    st.markdown(f"<span class='lang-badge'>➜ {tgt_lang}</span>", unsafe_allow_html=True)
    st.markdown(f"<div class='result-box'>{translated_text}</div>", unsafe_allow_html=True)

    # Stats
    words = len(translated_text.split())
    chars = len(translated_text)
    st.markdown(
        f"<div class='stats-row'>"
        f"<div class='stat-chip'>📝 {words} words</div>"
        f"<div class='stat-chip'>🔤 {chars} chars</div>"
        f"</div>",
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            "⬇️ Download Translation", translated_text,
            file_name="translation.txt", mime="text/plain"
        )
    with col2:
        if speak_output:
            try:
                lang_code = get_language_code(tgt_lang)
                audio_path = text_to_speech(translated_text, lang_code)
                with open(audio_path, "rb") as f:
                    st.audio(f.read(), format="audio/mp3")
            except Exception:
                st.info("🔇 Audio not available for this language.")

    # Save to history
    st.session_state.history.append({"from": original_text[:100], "to": translated_text[:100]})

# ── Tabs ─────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["✏️ Text", "💬 Conversation", "🎤 Voice", "📄 File"])

# ── Tab 1: Text Translation ──────────────────────────────────────────────
with tab1:
    st.markdown("#### ✏️ Enter text to translate")
    input_text = st.text_area(
        "Text input", height=200,
        placeholder="Type or paste your text here...",
        label_visibility="collapsed"
    )

    if input_text:
        words_in = len(input_text.split())
        chars_in = len(input_text)
        st.caption(f"📝 {words_in} words · 🔤 {chars_in} characters")

    if st.button("🌐 Translate Text", key="btn_text"):
        if not input_text or not input_text.strip():
            st.warning("Please enter some text to translate.")
        elif not is_configured():
            st.error("API key is not configured. Please check your .env file.")
        else:
            with st.spinner("✨ Translating..."):
                try:
                    result = translate_text(input_text, target_lang, source_lang)
                    st.success("✅ Translation complete!")
                    render_result(input_text, result, target_lang)
                except Exception as e:
                    st.error(f"Translation failed: {e}")

# ── Tab 2: Conversation Mode ─────────────────────────────────────────────
with tab2:
    st.markdown("#### 💬 Real-Time Conversation Translator")
    st.caption("Two people speaking different languages — messages are auto-translated for each side.")

    col_a, col_b = st.columns(2)
    with col_a:
        lang_a = st.selectbox("Person A speaks", get_language_names(False), index=0, key="conv_lang_a")
    with col_b:
        lang_b = st.selectbox("Person B speaks", get_language_names(False), index=5, key="conv_lang_b")

    # Initialize conversation state
    if "conversation" not in st.session_state:
        st.session_state.conversation = []

    # Display conversation history
    if st.session_state.conversation:
        st.markdown("---")
        for msg in st.session_state.conversation:
            if msg["speaker"] == "A":
                st.markdown(
                    f"<div class='chat-bubble-a'>"
                    f"<div class='chat-speaker'>🧑 Person A ({msg['lang']})</div>"
                    f"<div class='chat-original'>{msg['text']}</div>"
                    f"<div class='chat-translated'>↳ {msg['translated']}</div>"
                    f"</div>", unsafe_allow_html=True
                )
            else:
                st.markdown(
                    f"<div class='chat-bubble-b'>"
                    f"<div class='chat-speaker chat-speaker-b'>🧑 Person B ({msg['lang']})</div>"
                    f"<div class='chat-original'>{msg['text']}</div>"
                    f"<div class='chat-translated'>↳ {msg['translated']}</div>"
                    f"</div>", unsafe_allow_html=True
                )
        st.markdown("---")

    # Input for Person A and Person B
    col_input_a, col_input_b = st.columns(2)
    with col_input_a:
        msg_a = st.text_input("Person A says:", placeholder=f"Type in {lang_a}...", key="msg_a")
        if st.button("📤 Send as Person A", key="btn_send_a"):
            if msg_a and is_configured():
                with st.spinner("Translating..."):
                    try:
                        translated = translate_conversation(msg_a, lang_a, lang_b, st.session_state.conversation)
                        st.session_state.conversation.append({
                            "speaker": "A", "lang": lang_a,
                            "text": msg_a, "translated": translated
                        })
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")
            elif not is_configured():
                st.error("Set your API key in the sidebar.")

    with col_input_b:
        msg_b = st.text_input("Person B says:", placeholder=f"Type in {lang_b}...", key="msg_b")
        if st.button("📤 Send as Person B", key="btn_send_b"):
            if msg_b and is_configured():
                with st.spinner("Translating..."):
                    try:
                        translated = translate_conversation(msg_b, lang_b, lang_a, st.session_state.conversation)
                        st.session_state.conversation.append({
                            "speaker": "B", "lang": lang_b,
                            "text": msg_b, "translated": translated
                        })
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")
            elif not is_configured():
                st.error("Set your API key in the sidebar.")

    if st.session_state.conversation:
        if st.button("🗑️ Clear Conversation", key="btn_clear_conv"):
            st.session_state.conversation = []
            st.rerun()

# ── Tab 3: Voice Translation ─────────────────────────────────────────────
with tab3:
    st.markdown("#### 🎤 Voice Translation")

    if not VOICE_AVAILABLE:
        st.warning(
            "🎤 Voice input requires the `SpeechRecognition` package and a microphone. "
            "This feature works only when running locally. Use the Text or File tab instead."
        )
    else:
        st.info("Click the button below and speak clearly into your microphone.")
        if st.button("🎤 Record & Translate", key="btn_voice"):
            if not is_configured():
                st.error("API key is not configured. Please check your .env file.")
            else:
                recognizer = sr.Recognizer()
                try:
                    with sr.Microphone() as source:
                        st.write("🔴 **Listening...** Speak now!")
                        recognizer.adjust_for_ambient_noise(source, duration=1)
                        audio = recognizer.listen(source, timeout=10, phrase_time_limit=15)

                    st.write("⏳ Processing speech...")
                    # Use source language for speech recognition if specified
                    src_code = get_language_code(source_lang) if source_lang != "Auto Detect" else "en"
                    spoken_text = recognizer.recognize_google(audio, language=src_code)

                    st.markdown(f"**🗣️ You said:** {spoken_text}")
                    st.markdown("---")

                    with st.spinner("✨ Translating..."):
                        result = translate_text(spoken_text, target_lang, source_lang)
                        st.success("✅ Translation complete!")
                        render_result(spoken_text, result, target_lang)

                except sr.WaitTimeoutError:
                    st.error("⏰ No speech detected. Please try again.")
                except sr.UnknownValueError:
                    st.error("😕 Could not understand audio. Please speak more clearly.")
                except Exception as e:
                    st.error(f"🎤 Microphone error: {e}")

# ── Tab 4: File Translation ──────────────────────────────────────────────
with tab4:
    st.markdown("#### 📄 Translate Documents")
    st.caption("Upload PDF, DOCX, or TXT files to extract and translate their content.")

    uploaded_file = st.file_uploader(
        "Upload a document",
        type=["pdf", "txt", "docx"],
        label_visibility="collapsed"
    )

    if uploaded_file:
        file_size_kb = len(uploaded_file.getvalue()) / 1024
        st.success(f"✅ **{uploaded_file.name}** uploaded ({file_size_kb:.1f} KB)")

        if st.button("📄 Extract & Translate", key="btn_file"):
            if not is_configured():
                st.error("API key is not configured. Please check your .env file.")
            else:
                with st.spinner("📖 Reading file..."):
                    try:
                        file_text = extract_text_from_file(uploaded_file)
                    except ValueError as e:
                        st.error(str(e))
                        file_text = ""

                if file_text:
                    with st.expander("📄 Extracted Text Preview", expanded=False):
                        st.text(file_text[:2000] + ("..." if len(file_text) > 2000 else ""))

                    with st.spinner("✨ Translating document..."):
                        try:
                            # For very long texts, translate in chunks
                            if len(file_text) > 10000:
                                st.info("📚 Large document detected — translating in sections...")
                                chunks = [file_text[i:i+8000] for i in range(0, len(file_text), 8000)]
                                translated_parts = []
                                progress = st.progress(0)
                                for idx, chunk in enumerate(chunks):
                                    part = translate_text(chunk, target_lang, source_lang)
                                    translated_parts.append(part)
                                    progress.progress((idx + 1) / len(chunks))
                                result = "\n\n".join(translated_parts)
                            else:
                                result = translate_text(file_text, target_lang, source_lang)

                            st.success("✅ Document translated!")
                            render_result(file_text, result, target_lang)
                        except Exception as e:
                            st.error(f"Translation failed: {e}")
                else:
                    st.error("Could not extract text from this file. Make sure it contains readable text.")

# ── Footer ───────────────────────────────────────────────────────────────
st.markdown("---")
