import base64
import time
import streamlit as st
import streamlit.components.v1 as components
from google import genai
from google.genai import types


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Jarvis Vision Chat",
    page_icon="🎯",
    layout="centered",
)


# ============================================================
# DESIGN TOKENS
# ------------------------------------------------------------
# Theme: an "object-detection annotation feed" — a nod to
# YOLO/CV work. Every message sits inside a bounding-box frame
# with corner brackets and a confidence-style label chip,
# instead of generic chat bubbles.
# ============================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;500&family=JetBrains+Mono:wght@400;500&display=swap');

    :root {
        --bg-deep:      #0A0E12;
        --bg-panel:     #121821;
        --bg-panel-2:   #171F2A;
        --line:         #223040;
        --text-main:    #E7EDF3;
        --text-muted:   #7C8A99;
        --cyan:         #4FE3C1;
        --amber:        #F5A623;
    }

    html, body, [class*="css"]  {
        font-family: 'Inter', sans-serif;
        color: var(--text-main);
    }

    .stApp {
        background:
            radial-gradient(circle at 15% 0%, rgba(79,227,193,0.06), transparent 40%),
            radial-gradient(circle at 85% 10%, rgba(245,166,35,0.05), transparent 35%),
            var(--bg-deep);
        background-attachment: fixed;
    }

    /* ---------- HUD HEADER ---------- */
    .hud-header {
        text-align: center;
        padding: 22px 0 16px 0;
        margin-bottom: 6px;
        border-bottom: 1px solid var(--line);
        position: relative;
        overflow: hidden;
    }
    .hud-eyebrow {
        font-family: 'JetBrains Mono', monospace;
        font-size: 11px;
        letter-spacing: 4px;
        color: var(--cyan);
        opacity: 0.8;
    }

    /* ---- Attractive title: gradient fill on the accent word,
       a slow "breathing" glow, and a thin bracket motif so it
       still reads as part of the detection-HUD identity ---- */
    .hud-title {
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 700;
        font-size: 38px;
        letter-spacing: 1px;
        margin: 8px 0 4px 0;
        display: inline-flex;
        align-items: center;
        gap: 10px;
    }
    .hud-title .bracket {
        color: var(--line);
        font-weight: 500;
        font-size: 30px;
    }
    .hud-title .accent {
        background: linear-gradient(100deg, var(--cyan) 0%, #8FF4E0 35%, var(--amber) 100%);
        -webkit-background-clip: text;
        background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: breathe-glow 3.4s ease-in-out infinite;
    }
    @keyframes breathe-glow {
        0%, 100% { filter: drop-shadow(0 0 2px rgba(79,227,193,0.15)); }
        50%      { filter: drop-shadow(0 0 10px rgba(79,227,193,0.45)); }
    }
    .hud-sub {
        font-family: 'JetBrains Mono', monospace;
        font-size: 12px;
        color: var(--text-muted);
        letter-spacing: 0.5px;
    }
    .hud-scan {
        position: absolute;
        left: -100%;
        top: 0;
        width: 60%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(79,227,193,0.18), transparent);
        animation: scan 1.8s ease-out 1;
    }
    @keyframes scan {
        from { left: -60%; }
        to   { left: 110%; }
    }
    @media (prefers-reduced-motion: reduce) {
        .hud-scan { animation: none; }
        .hud-title .accent { animation: none; }
    }

    /* ---------- MESSAGE FRAME (bounding box) ---------- */
    .msg-row { display: flex; margin: 14px 0; }
    .msg-row.user { justify-content: flex-end; }
    .msg-row.assistant { justify-content: flex-start; }

    .msg-frame {
        position: relative;
        max-width: 78%;
        padding: 14px 16px 12px 16px;
        background: var(--bg-panel);
        border: 1px solid var(--line);
        border-radius: 4px;
    }
    .msg-frame::before, .msg-frame::after,
    .msg-frame .corner-tl, .msg-frame .corner-br {
        content: "";
        position: absolute;
        width: 12px;
        height: 12px;
    }
    .msg-frame.assistant { border-color: rgba(79,227,193,0.35); }
    .msg-frame.user { border-color: rgba(245,166,35,0.35); }

    .corner-tl {
        top: -1px; left: -1px;
        border-top: 2px solid var(--corner-color);
        border-left: 2px solid var(--corner-color);
    }
    .corner-br {
        bottom: -1px; right: -1px;
        border-bottom: 2px solid var(--corner-color);
        border-right: 2px solid var(--corner-color);
    }
    .msg-frame.assistant { --corner-color: var(--cyan); }
    .msg-frame.user { --corner-color: var(--amber); }

    .msg-tag {
        font-family: 'JetBrains Mono', monospace;
        font-size: 10px;
        letter-spacing: 1px;
        text-transform: uppercase;
        margin-bottom: 6px;
        display: flex;
        justify-content: space-between;
        gap: 10px;
    }
    .msg-frame.assistant .msg-tag { color: var(--cyan); }
    .msg-frame.user .msg-tag { color: var(--amber); }
    .msg-tag .meta { color: var(--text-muted); }

    .msg-body {
        font-size: 15px;
        line-height: 1.55;
        color: var(--text-main);
        white-space: pre-wrap;
    }

    .msg-images {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-bottom: 10px;
    }
    .msg-images img {
        width: 96px;
        height: 96px;
        object-fit: cover;
        border-radius: 3px;
        border: 1px solid var(--corner-color);
    }

    /* ---------- SIDEBAR ---------- */
    section[data-testid="stSidebar"] {
        background: var(--bg-panel);
        border-right: 1px solid var(--line);
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        font-family: 'Space Grotesk', sans-serif;
    }

    /* ---------- UPLOAD DROPZONE ---------- */
    div[data-testid="stFileUploaderDropzone"] {
        background: var(--bg-panel-2) !important;
        border: 1.5px dashed rgba(79,227,193,0.4) !important;
        border-radius: 4px !important;
    }

    /* ---------- CHAT INPUT ---------- */
    div[data-testid="stChatInput"] {
        border: 1px solid var(--line);
        border-radius: 4px;
        background: var(--bg-panel);
    }

    .pending-label {
        font-family: 'JetBrains Mono', monospace;
        font-size: 10px;
        letter-spacing: 1px;
        color: var(--text-muted);
        text-transform: uppercase;
        margin-bottom: 4px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="hud-header">'
    '<div class="hud-scan"></div>'
    '<div class="hud-eyebrow">// MULTIMODAL INFERENCE FEED</div>'
    '<div class="hud-title">'
    '<span class="bracket">[</span>JARVIS <span class="accent">VISION</span> CHAT<span class="bracket">]</span>'
    '</div>'
    '<div class="hud-sub">text + image reasoning · streamed output</div>'
    '</div>',
    unsafe_allow_html=True,
)


# ============================================================
# MODELS
# ============================================================

MODEL_OPTIONS = {
    "Gemini 3.5 Flash (fast, cheap, default)": "gemini-3.5-flash",
    "Gemini 3.5 Flash-Lite (fastest, lowest cost)": "gemini-3.5-flash-lite",
    "Gemini 3.7 Flash (newer, higher quality)": "gemini-3.7-flash",
}

DEFAULT_SYSTEM_PROMPT = (
    "You are a helpful, concise, and friendly AI assistant. "
    "Answer clearly, use short paragraphs or bullet points where useful, "
    "and say when you are not sure about something. "
    "If the user attaches images, analyze them carefully before responding."
)


# ============================================================
# CLIENT
# ============================================================

@st.cache_resource(show_spinner=False)
def get_client(api_key: str) -> genai.Client:
    return genai.Client(api_key=api_key)


try:
    api_key = st.secrets["GEMINI_API_KEY"]
    client = get_client(api_key)
except Exception:
    st.error(
        "Gemini API key not found. "
        "Please add GEMINI_API_KEY to .streamlit/secrets.toml"
    )
    st.stop()


# ============================================================
# SESSION STATE
# ============================================================

defaults = {
    "messages": [],               # [{"role", "text", "images":[{"data_b64","mime"}]}]
    "system_prompt": DEFAULT_SYSTEM_PROMPT,
    "model_name": MODEL_OPTIONS["Gemini 3.5 Flash (fast, cheap, default)"],
    "temperature": 0.7,
    "max_output_tokens": 1024,
    "top_p": 0.95,
    "top_k": 40,
    "total_tokens_used": 0,
    "chat_session": None,
    "chat_session_key": None,
    "pending_images": [],         # [{"bytes", "mime", "name"}]
    "uploader_key": 0,
    "voice_greeted": False,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ============================================================
# VOICE GREETING (once per session, on startup)
# ------------------------------------------------------------
# Uses the browser's built-in Web Speech API — no extra
# libraries or API calls needed. Some browsers (notably
# Chrome) block audio/speech until the user has interacted
# with the page at least once, so the greeting may only play
# after the first click if it's blocked on load.
# ============================================================

if not st.session_state.voice_greeted:
    st.session_state.voice_greeted = True
    components.html(
        """
        <script>
            try {
                const synth = window.speechSynthesis;
                const utter = new SpeechSynthesisUtterance(
                    "Hey, I'm Jarvis. How can I help you today?"
                );
                utter.rate = 1;
                utter.pitch = 1;
                synth.speak(utter);
            } catch (e) {}
        </script>
        """,
        height=0,
    )


def get_chat_config() -> types.GenerateContentConfig:
    return types.GenerateContentConfig(
        system_instruction=st.session_state.system_prompt,
        temperature=st.session_state.temperature,
        top_p=st.session_state.top_p,
        top_k=st.session_state.top_k,
        max_output_tokens=st.session_state.max_output_tokens,
    )


def get_or_create_chat_session():
    key = (
        st.session_state.model_name,
        st.session_state.system_prompt,
        st.session_state.temperature,
        st.session_state.top_p,
        st.session_state.top_k,
        st.session_state.max_output_tokens,
    )
    if st.session_state.chat_session is None or st.session_state.chat_session_key != key:
        st.session_state.chat_session = client.chats.create(
            model=st.session_state.model_name,
            config=get_chat_config(),
        )
        st.session_state.chat_session_key = key
    return st.session_state.chat_session


# ============================================================
# AUTO-SCROLL HELPER
# ------------------------------------------------------------
# Streamlit doesn't auto-scroll the page when new chat content
# is appended, so we inject a tiny invisible JS component that
# scrolls the main view container to the bottom. The timestamp
# comment forces the component to re-run every time it's called
# (otherwise Streamlit skips re-executing identical HTML).
# ============================================================

def scroll_to_bottom():
    components.html(
        f"""
        <script>
            const doc = window.parent.document;
            const container =
                doc.querySelector('section.main') ||
                doc.querySelector('[data-testid="stAppViewContainer"]') ||
                doc.scrollingElement;
            if (container) {{
                container.scrollTo({{ top: container.scrollHeight, behavior: 'smooth' }});
            }}
        </script>
        <!-- {time.time()} -->
        """,
        height=0,
    )


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:
    st.header("⚙️ Settings")

    st.write("### Model")
    model_label = st.selectbox(
        "Choose a model",
        options=list(MODEL_OPTIONS.keys()),
        index=list(MODEL_OPTIONS.values()).index(st.session_state.model_name),
    )
    st.session_state.model_name = MODEL_OPTIONS[model_label]

    st.write("### System Prompt")
    st.session_state.system_prompt = st.text_area(
        "Instructions the model always follows",
        value=st.session_state.system_prompt,
        height=100,
    )

    st.write("### Generation Parameters")
    st.session_state.temperature = st.slider(
        "Temperature (creativity)", 0.0, 2.0, st.session_state.temperature, 0.05
    )
    st.session_state.top_p = st.slider(
        "Top-p (nucleus sampling)", 0.0, 1.0, st.session_state.top_p, 0.05
    )
    st.session_state.top_k = st.slider("Top-k", 1, 100, st.session_state.top_k, 1)
    st.session_state.max_output_tokens = st.slider(
        "Max output tokens", 128, 8192, st.session_state.max_output_tokens, 128
    )

    stream_enabled = st.toggle("Stream responses", value=True)
    autoscroll_enabled = st.toggle("Auto-scroll while replying", value=True)

    st.divider()

    st.write("### Chat Controls")
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.chat_session = None
        st.session_state.chat_session_key = None
        st.session_state.total_tokens_used = 0
        st.session_state.pending_images = []
        st.session_state.uploader_key += 1
        st.rerun()

    st.divider()
    st.caption(f"Total tokens used this session: **{st.session_state.total_tokens_used}**")
    st.caption("Your API key is stored in Streamlit secrets.")


# ============================================================
# HELPERS
# ============================================================

def render_message(role: str, text: str, images: list):
    corner_class = "assistant" if role == "assistant" else "user"
    label = "JARVIS" if role == "assistant" else "YOU"
    meta = st.session_state.model_name if role == "assistant" else f"{len(images)} image(s)" if images else ""

    img_html = ""
    if images:
        thumbs = "".join(
            f'<img src="data:{img["mime"]};base64,{img["data_b64"]}" />' for img in images
        )
        img_html = f'<div class="msg-images">{thumbs}</div>'

    html = (
        f'<div class="msg-row {corner_class}">'
        f'<div class="msg-frame {corner_class}">'
        f'<div class="corner-tl"></div>'
        f'<div class="corner-br"></div>'
        f'<div class="msg-tag"><span>{label}</span><span class="meta">{meta}</span></div>'
        f'{img_html}'
        f'<div class="msg-body">{text}</div>'
        f'</div>'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


# ============================================================
# CHAT HISTORY
# ============================================================

for message in st.session_state.messages:
    render_message(message["role"], message["text"], message.get("images", []))

# Land at the bottom of the conversation on every normal page load/rerun.
scroll_to_bottom()


# ============================================================
# IMAGE UPLOAD (attach to next message)
# ============================================================

uploaded_files = st.file_uploader(
    "Attach image(s) for Gemini to analyze",
    type=["png", "jpg", "jpeg", "webp"],
    accept_multiple_files=True,
    key=f"uploader_{st.session_state.uploader_key}",
    label_visibility="collapsed",
)

if uploaded_files:
    st.session_state.pending_images = [
        {"bytes": f.getvalue(), "mime": f.type or "image/png", "name": f.name}
        for f in uploaded_files
    ]

if st.session_state.pending_images:
    st.markdown('<div class="pending-label">Attached — will be sent with your next message</div>', unsafe_allow_html=True)
    cols = st.columns(min(len(st.session_state.pending_images), 6))
    for i, img in enumerate(st.session_state.pending_images):
        with cols[i % len(cols)]:
            st.image(img["bytes"], use_container_width=True)


# ============================================================
# USER INPUT
# ============================================================

prompt = st.chat_input("Ask Jarvis anything, or attach an image above...")


# ============================================================
# PROCESS USER MESSAGE
# ============================================================

if prompt:
    pending = st.session_state.pending_images
    pending_for_display = [
        {"data_b64": base64.b64encode(img["bytes"]).decode("utf-8"), "mime": img["mime"]}
        for img in pending
    ]

    # Display + save user message
    render_message("user", prompt, pending_for_display)
    st.session_state.messages.append(
        {"role": "user", "text": prompt, "images": pending_for_display}
    )
    scroll_to_bottom()

    # Build multimodal parts: images first, then the text prompt
    parts = [
        types.Part.from_bytes(data=img["bytes"], mime_type=img["mime"]) for img in pending
    ]
    parts.append(types.Part.from_text(text=prompt))

    # Clear the pending attachments now that they're queued to send
    st.session_state.pending_images = []
    st.session_state.uploader_key += 1

    chat = get_or_create_chat_session()

    placeholder = st.empty()
    answer = ""
    usage = None
    chunk_count = 0

    try:
        if stream_enabled:
            for chunk in chat.send_message_stream(parts):
                if chunk.text:
                    answer += chunk.text
                    with placeholder.container():
                        render_message("assistant", answer + "▌", [])
                    chunk_count += 1
                    # Scroll on every chunk so the reply stays in view as it
                    # types out, without spamming the browser too heavily.
                    if autoscroll_enabled and chunk_count % 2 == 0:
                        scroll_to_bottom()
            usage = getattr(chunk, "usage_metadata", None)
        else:
            response = chat.send_message(parts)
            answer = response.text
            usage = getattr(response, "usage_metadata", None)

        with placeholder.container():
            render_message("assistant", answer, [])

        if autoscroll_enabled:
            scroll_to_bottom()

        if usage and getattr(usage, "total_token_count", None):
            st.session_state.total_tokens_used += usage.total_token_count

    except Exception as e:
        answer = f"❌ Sorry, something went wrong.\n\nError: `{str(e)}`"
        with placeholder.container():
            render_message("assistant", answer, [])
        scroll_to_bottom()

    st.session_state.messages.append({"role": "assistant", "text": answer, "images": []})
    st.rerun()