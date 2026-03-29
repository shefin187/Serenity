"""
main.py
CLI version of Serenity with memory + RAG support.
Run with: python main.py
"""

from dotenv import load_dotenv
load_dotenv()

import sys
from agent import chat, reset_session
from rag_engine import build_vectorstore

SESSION_ID = "cli_session"

def main():
    print("\n🌿 ══════════════════════════════════════════════")
    print("      Serenity — Mental Health Check-in Bot     ")
    print("      with Memory + RAG Knowledge System        ")
    print("🌿 ══════════════════════════════════════════════\n")

    # Build RAG on startup
    try:
        build_vectorstore()
        print("✅ Knowledge base loaded.\n")
    except Exception as e:
        print(f"⚠️  Knowledge base warning: {e}")
        print("   Continuing without RAG context.\n")

    print("Commands: 'reset' to clear memory | 'exit' to quit\n")
    print("Serenity: Hello! I'm Serenity. How are you feeling today?\n")

    while True:
        try:
            user_input = input("You: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ["exit", "quit", "bye"]:
                print("\nSerenity: Take good care of yourself. Remember — you can come back anytime. 💚\n")
                sys.exit(0)

            if user_input.lower() == "reset":
                reset_session(SESSION_ID)
                print("\nSerenity: Memory cleared. Fresh start — how are you feeling right now?\n")
                continue

            result = chat(session_id=SESSION_ID, user_message=user_input)
            print(f"\nSerenity: {result['response']}")
            if result.get("rag_context_used"):
                print(f"  [📚 Knowledge base consulted]")
            if result.get("memories_used", 0) > 0:
                print(f"  [🧠 {result['memories_used']} previous messages remembered]")
            print()

        except KeyboardInterrupt:
            print("\n\nSerenity: Take care. You're not alone. 💚\n")
            sys.exit(0)
        except Exception as e:
            print(f"\n⚠️  Error: {e}")
            print("Please check your .env file has a valid GOOGLE_API_KEY.\n")


if __name__ == "__main__":
    main()
