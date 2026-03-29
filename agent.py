"""
agent.py
Core LangChain agent with:
- Google Gemini 1.5 Flash LLM
- Persistent conversation memory (per session)
- RAG context injection from local knowledge base
- Tool calling (mood logging + activity suggestions)
"""

import os
from dotenv import load_dotenv
load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import create_tool_calling_agent, AgentExecutor

from tools import tools
from memory_manager import (
    get_langchain_messages,
    append_message,
    reset_memory
)
from rag_engine import retrieve_context


SYSTEM_PROMPT = """You are Serenity, a warm and empathetic mental health check-in companion.

Your character:
- Genuinely caring, non-judgmental, and patient
- You listen deeply before offering suggestions
- You validate feelings before giving advice
- You speak like a trusted friend, not a clinical bot
- You never diagnose, prescribe, or replace professional help

Your responsibilities each turn:
1. Read the user's message and any conversation history carefully
2. If relevant knowledge context is provided below, weave it naturally into your response — don't quote it robotically
3. Acknowledge the user's feelings with empathy first
4. Call `suggest_activity` with the user's emotional state to get a recommendation
5. Call `log_mood_entry` with a brief summary of what the user shared
6. Respond conversationally — warm, grounded, and helpful

Relevant knowledge from your mental health library:
{rag_context}

Important rules:
- NEVER output raw JSON to the user
- NEVER say "I am an AI" in a cold, distancing way
- If the user seems in crisis or mentions self-harm, always provide crisis resources:
  India: iCall 9152987821 | Vandrevala Foundation 1860-2662-345 (24/7)
  International: Crisis Text Line — text HOME to 741741
- Keep responses warm but concise (3-5 sentences typically)
- Use the user's own words back to them to show you heard them
"""


def get_llm():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "GOOGLE_API_KEY not found. Please create a .env file with your Gemini API key."
        )
    return ChatGoogleGenerativeAI(
        model="gemini-1.5-flash",
        temperature=0.4,
        google_api_key=api_key,
        convert_system_message_to_human=False
    )


def build_executor(rag_context: str = ""):
    """Build a fresh AgentExecutor with injected RAG context."""
    llm = get_llm()

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ]).partial(rag_context=rag_context or "No specific knowledge retrieved for this query.")

    agent = create_tool_calling_agent(llm=llm, prompt=prompt, tools=tools)
    executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=False,
        handle_parsing_errors=True,
        max_iterations=4,
        return_intermediate_steps=False
    )
    return executor


def chat(session_id: str, user_message: str) -> dict:
    """
    Process a user message with full memory + RAG support.
    Returns dict with response text and metadata.
    """
    # 1. Retrieve relevant RAG context
    rag_context = retrieve_context(user_message)
    rag_used = bool(rag_context)

    # 2. Load persistent conversation history
    chat_history = get_langchain_messages(session_id)
    memories_count = len(chat_history)

    # 3. Build agent with RAG context baked into system prompt
    executor = build_executor(rag_context=rag_context)

    # 4. Run the agent
    try:
        result = executor.invoke({
            "input": user_message,
            "chat_history": chat_history,
        })
        response_text = result.get("output", "").strip()

        if not response_text:
            response_text = "I'm here for you. Could you tell me a little more about how you're feeling?"

    except Exception as e:
        error_msg = str(e)
        if "API_KEY" in error_msg.upper() or "authentication" in error_msg.lower():
            response_text = (
                "⚠️ API key error: Please check that your GOOGLE_API_KEY is correct in the .env file. "
                "Get a free key at https://aistudio.google.com/app/apikey"
            )
        elif "quota" in error_msg.lower() or "rate" in error_msg.lower():
            response_text = "⚠️ API rate limit reached. Please wait a moment and try again."
        else:
            print(f"[Agent] Error: {error_msg}")
            response_text = "I'm having a moment of difficulty — could you try again? I'm still here."

    # 5. Persist both sides of the conversation
    append_message(session_id, "human", user_message)
    append_message(session_id, "ai", response_text)

    return {
        "response": response_text,
        "session_id": session_id,
        "memories_used": memories_count,
        "rag_context_used": rag_used,
    }


def reset_session(session_id: str) -> None:
    """Clear memory for a session."""
    reset_memory(session_id)
