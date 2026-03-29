# 🌿 Serenity — AI Mental Health Companion

> A compassionate mental health check-in bot built with **LangChain + Google Gemini**, featuring **persistent memory**, a **RAG knowledge system**, and a beautiful web UI.

![Python](https://img.shields.io/badge/Python-3.10+-3776ab?style=flat-square&logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-0.3-1C3C3C?style=flat-square)
![Gemini](https://img.shields.io/badge/Gemini-1.5_Flash-4285F4?style=flat-square&logo=google&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-black?style=flat-square&logo=flask)
![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_Store-ff6b35?style=flat-square)

---

## ✨ Features

| Feature | Details |
|---|---|
| 🧠 **Persistent Memory** | Remembers past conversations per session, survives restarts |
| 📚 **RAG Knowledge Base** | Retrieves evidence-based mental health tips relevant to each message |
| 🤖 **Gemini 1.5 Flash** | Fast, capable LLM via LangChain's tool-calling agent |
| 🛠️ **LangChain Tools** | Mood logging to file + activity suggestion engine |
| 🌐 **Web UI** | Beautiful, responsive chat interface with sidebar mood chips |
| 📋 **Mood Logs** | All check-ins saved locally by date |
| 💬 **CLI Mode** | Terminal version also available |

---

## 📁 Project Structure

```
serenity/
├── 📄 app.py              ← Flask REST API (backend for web UI)
├── 📄 agent.py            ← Core LangChain agent (Memory + RAG + Tools)
├── 📄 memory_manager.py   ← Persistent per-session conversation memory
├── 📄 rag_engine.py       ← RAG system (ChromaDB + sentence-transformers)
├── 📄 tools.py            ← Mood logging + activity suggestion tools
├── 📄 schema.py           ← Pydantic models
├── 📄 main.py             ← CLI version
├── 🌐 index.html          ← Web UI (open in browser)
├── 📄 requirements.txt    ← Python dependencies
├── 📄 .env.example        ← Template for API key
├── 📄 .gitignore
├── 📁 rag_docs/           ← Knowledge base text files (editable)
│   ├── anxiety.txt
│   ├── depression.txt
│   ├── stress.txt
│   ├── sleep.txt
│   └── gratitude.txt
├── 📁 logs/               ← Auto-created, stores daily mood logs
├── 📁 memory/             ← Auto-created, stores session memories
└── 📁 chroma_db/          ← Auto-created, vector store
```

---

## ⚡ Quick Start

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/serenity-mental-health-bot.git
cd serenity-mental-health-bot
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate       # Mac / Linux
venv\Scripts\activate          # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```
> ⏱️ First install takes 2-3 minutes (downloads sentence-transformer model ~90MB)

### 4. Set up your API key
```bash
cp .env.example .env
```
Edit `.env` and add your key:
```
GOOGLE_API_KEY=AIza...your_key_here
```
Get a **free** key at [https://aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)

### 5. Run the backend
```bash
python app.py
```
> First run builds the RAG vector store (~10 seconds). Subsequent runs load instantly.

### 6. Open the web UI
Open `index.html` in your browser. Enter your API key in the popup and start chatting!

---

## 🖥️ CLI Mode

Prefer the terminal? Run:
```bash
python main.py
```

---

## 🏗️ Architecture

```
User Message
     │
     ▼
[Web UI / CLI]
     │
     ▼
[Flask API — app.py]
     │
     ├──► [RAG Engine] ──► ChromaDB ──► Relevant knowledge chunks
     │
     ├──► [Memory Manager] ──► Load session history (JSON)
     │
     ▼
[LangChain Agent — agent.py]
     │  (Gemini 1.5 Flash + System prompt with RAG context + Chat history)
     │
     ├──► Tool: suggest_activity(mood) ──► Returns self-care tip
     ├──► Tool: log_mood_entry(text)   ──► Saves to logs/YYYYMMDD_log.txt
     │
     ▼
[Agent Response]
     │
     ├──► Save to memory (memory/session_id.json)
     └──► Return to user
```

---

## 📚 Extending the Knowledge Base

Add any `.txt` file to `rag_docs/` with mental health content, then delete `chroma_db/` and restart to rebuild:
```bash
rm -rf chroma_db/
python app.py
```

Or add content dynamically via API:
```bash
curl -X POST http://localhost:5000/rag/add \
  -H "Content-Type: application/json" \
  -d '{"text": "Your new knowledge content here...", "metadata": {"topic": "mindfulness"}}'
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/chat` | Send a message |
| POST | `/reset` | Clear session memory |
| GET | `/logs` | Retrieve mood logs |
| GET | `/memory/<session_id>` | Memory stats for a session |
| POST | `/rag/add` | Add content to knowledge base |
| GET | `/sessions` | List all sessions with memory |

**Chat request body:**
```json
{
  "message": "I've been feeling anxious all day",
  "session_id": "my_session_123"
}
```

---

## ⚠️ Important Disclaimer

Serenity is a **supportive companion tool**, not a replacement for professional mental health care. If you or someone you know is in crisis:

- 🇮🇳 **iCall (India):** 9152987821
- 🇮🇳 **Vandrevala Foundation:** 1860-2662-345 (24/7)
- 🌍 **Crisis Text Line:** Text HOME to 741741
- 🌍 **International Association for Suicide Prevention:** https://www.iasp.info/resources/Crisis_Centres/

---

## 🤝 Contributing

Pull requests welcome! Please open an issue first for major changes.

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
