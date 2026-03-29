"""
app.py
Flask REST API backend for Serenity.
Run with: python app.py
"""

import os
import datetime
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

from flask import Flask, request, jsonify
from flask_cors import CORS

from agent import chat, reset_session
from memory_manager import get_memory_summary, list_sessions
from rag_engine import build_vectorstore, add_document

app = Flask(__name__)
CORS(app, origins=["*"])  # Allow all origins for local dev

LOGS_DIR = Path("logs")
LOGS_DIR.mkdir(exist_ok=True)


# ── Startup: build vector store ──────────────────────────────────────────────
print("\n🌿 Serenity starting up...")
try:
    build_vectorstore()
    print("✅ RAG vector store ready.")
except Exception as e:
    print(f"⚠️  RAG init warning: {e}")
    print("   The app will still work without RAG context.")


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "Serenity API", "version": "2.0.0"})


@app.route("/chat", methods=["POST"])
def chat_endpoint():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid JSON body"}), 400

    message = (data.get("message") or "").strip()
    session_id = (data.get("session_id") or "default").strip()

    if not message:
        return jsonify({"error": "Message cannot be empty"}), 400

    if len(message) > 2000:
        return jsonify({"error": "Message too long (max 2000 characters)"}), 400

    result = chat(session_id=session_id, user_message=message)
    return jsonify(result)


@app.route("/reset", methods=["POST"])
def reset_endpoint():
    data = request.get_json(silent=True) or {}
    session_id = (data.get("session_id") or "default").strip()
    reset_session(session_id)
    return jsonify({"status": "reset", "session_id": session_id})


@app.route("/memory/<session_id>", methods=["GET"])
def memory_endpoint(session_id):
    summary = get_memory_summary(session_id)
    return jsonify(summary)


@app.route("/logs", methods=["GET"])
def logs_endpoint():
    try:
        log_files = []
        for f in sorted(LOGS_DIR.glob("*.txt"), reverse=True)[:7]:  # last 7 days
            with open(f, "r", encoding="utf-8") as lf:
                entries = [line.strip() for line in lf.readlines() if line.strip()]
            log_files.append({
                "date": f.stem.replace("_log", ""),
                "entries": entries
            })
        return jsonify({"logs": log_files})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/rag/add", methods=["POST"])
def rag_add_endpoint():
    """Dynamically add content to the RAG knowledge base."""
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "text field required"}), 400
    metadata = data.get("metadata", {})
    add_document(text, metadata)
    return jsonify({"status": "added", "length": len(text)})


@app.route("/sessions", methods=["GET"])
def sessions_endpoint():
    return jsonify({"sessions": list_sessions()})


# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"\n🌿 Serenity API running at http://localhost:{port}")
    print("   Open index.html in your browser to start chatting.\n")
    app.run(debug=False, port=port, host="0.0.0.0")
