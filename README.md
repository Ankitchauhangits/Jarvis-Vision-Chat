# 🎯 Gemini Vision Chat

A Streamlit-based AI chatbot powered by Google's Gemini API, styled with a
custom **object-detection annotation** UI — every message is framed like a
bounding box with corner brackets, inspired by computer-vision / YOLO-style
interfaces. Supports full multimodal conversations (text + images), streamed
responses, and live-tunable generation parameters.

---

## ✨ Features

- **Multimodal chat** — attach one or more images (`png`, `jpg`, `jpeg`, `webp`) and ask Gemini to analyze them alongside your text.
- **Streamed responses** — replies render token-by-token instead of waiting for the full output.
- **Custom design** — dark "vision lab" theme with bounding-box message frames, HUD-style header, and a scan-line load animation.
- **Tunable generation settings** — temperature, top-p, top-k, and max output tokens, adjustable live from the sidebar.
- **Editable system prompt** — control the assistant's tone and behavior without touching code.
- **Model picker** — switch between Gemini 3.5 Flash, Flash-Lite, and 3.7 Flash.
- **Persistent chat session** — uses Gemini's native chat-session object so history is tracked server-side instead of being re-sent every turn.
- **Token usage tracker** — see tokens used per turn and cumulatively per session.
- **One-click chat reset** — clears history, session, and pending attachments.

---

## 🛠️ Tech Stack

| Layer      | Tool                          |
|------------|--------------------------------|
| UI         | [Streamlit](https://streamlit.io) |
| AI model   | [Google Gemini API](https://ai.google.dev) via `google-genai` SDK |
| Language   | Python 3.9+                   |

---

## 📁 Project Structure

```
├── app.py                      # Main Streamlit application
├── requirements.txt            # Python dependencies
├── .streamlit/
│   └── secrets.toml            # Local API key (not committed to Git)
└── README.md
```

---

## 🚀 Getting Started (Local Setup)

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate       # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add your Gemini API key

Create a file at `.streamlit/secrets.toml` in the project root:

```toml
GEMINI_API_KEY = "your-gemini-api-key-here"
```

> Get a free API key from [Google AI Studio](https://aistudio.google.com/apikey).

⚠️ **Never commit `secrets.toml` to GitHub.** Add it to `.gitignore`.

### 5. Run the app

```bash
streamlit run app.py
```

The app will open automatically at `http://localhost:8501`.

---

## ☁️ Deployment (Streamlit Community Cloud)

1. Push your project to a GitHub repository (excluding `secrets.toml`).
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **New app**, select your repo, branch, and `app.py` as the main file.
4. Under **Advanced settings → Secrets**, paste:
   ```toml
   GEMINI_API_KEY = "your-gemini-api-key-here"
   ```
5. Click **Deploy**. You'll get a public URL like `https://yourapp.streamlit.app`.
6. Every future `git push` to the connected branch auto-redeploys the app.

---

## ⚙️ Configuration Options (Sidebar)

| Setting             | Description                                      |
|---------------------|---------------------------------------------------|
| Model               | Choose between Gemini 3.5 Flash / Flash-Lite / 3.7 Flash |
| System Prompt       | Instructions the model always follows              |
| Temperature         | Controls randomness/creativity (0 = focused, 2 = wild) |
| Top-p               | Nucleus sampling threshold                          |
| Top-k               | Limits sampling to top K tokens                     |
| Max Output Tokens   | Caps the length of each response                    |
| Stream Responses    | Toggle streamed vs. full-response output            |

---

## 📸 Usage

1. (Optional) Upload one or more images using the attachment area above the chat input.
2. Type your question or instruction in the chat box.
3. Press **Enter** — Gemini analyzes the image(s) and text together and streams back a response.
4. Use **Clear Chat** in the sidebar to start a fresh conversation.

---

## 🐛 Troubleshooting

- **"Gemini API key not found"** → Make sure `.streamlit/secrets.toml` exists locally, or that `GEMINI_API_KEY` is set in your deployment's Secrets.
- **404 / model not found error** → The exact model IDs available can vary by account/region. Run `client.models.list()` to see which models your API key can access, and update `MODEL_OPTIONS` in `app.py` accordingly.
- **Image not analyzed correctly** → Confirm the selected model supports vision input (Flash-Lite tiers sometimes have reduced multimodal support).

---

## 📄 License

This project is open for personal and educational use. Feel free to fork, modify, and build on it.

---

## 🙋 Author

Built by **Ankit Chauhan** — aspiring AI Engineer focused on Computer Vision, Deep Learning, and Generative AI.
GitHub: [Ankitchauhangits](https://github.com/Ankitchauhangits)
