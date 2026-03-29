"""
tools.py
LangChain tools: mood logging and activity suggestions.
"""

import os
import datetime
from pathlib import Path
from langchain.tools import Tool

LOGS_DIR = Path("logs")
LOGS_DIR.mkdir(exist_ok=True)


def log_mood_entry(entry: str) -> str:
    """Log the user's mood check-in to a dated log file."""
    try:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        date_str = datetime.datetime.now().strftime("%Y%m%d")
        filename = LOGS_DIR / f"{date_str}_log.txt"
        with open(filename, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] {entry}\n")
        return f"Mood entry logged at {timestamp}."
    except Exception as e:
        return f"Could not log entry: {str(e)}"


def suggest_activity(mood: str) -> str:
    """Suggest a self-care activity based on emotional state."""
    if not mood or not mood.strip():
        return "Take a few quiet minutes for yourself — gentle stretching or mindful breathing can help."

    mood_lower = mood.lower()

    mood_map = [
        (["anxious", "anxiety", "worried", "nervous", "panic", "fear"],
         "Try the 4-7-8 breathing technique: inhale 4 counts, hold 7, exhale 8. Repeat 4 times. "
         "Or try the 5-4-3-2-1 grounding method to anchor yourself in the present moment."),

        (["sad", "depressed", "unhappy", "down", "hopeless", "empty", "grief", "cry"],
         "Reach out to one person you trust — even a short text helps. "
         "Try a 10-minute walk outside; movement shifts mood neurochemically. "
         "Be gentle with yourself today."),

        (["angry", "frustrated", "irritated", "furious", "rage", "annoyed"],
         "Pause and do a grounding exercise — focus on your breath for 60 seconds. "
         "Physical movement (a brisk walk, jumping jacks) helps metabolize adrenaline quickly."),

        (["tired", "exhausted", "fatigue", "sleepy", "drained", "no energy"],
         "A 10-20 minute power nap can restore alertness without grogginess. "
         "If that's not possible, step outside for 5 minutes — natural light signals wakefulness to your brain."),

        (["stressed", "overwhelmed", "pressure", "too much", "burnout", "overworked"],
         "Try the Pomodoro technique: work 25 minutes, then rest 5. "
         "Write down everything on your mind — offloading to paper reduces cognitive load immediately."),

        (["lonely", "alone", "isolated", "no one", "disconnected"],
         "Send a message to someone you haven't spoken to in a while. "
         "Even brief social contact — a text, a wave — has measurable mood benefits. You are not alone."),

        (["calm", "peaceful", "relaxed", "good", "fine", "okay"],
         "This is a good moment to practice savoring — slow down and really notice what feels right. "
         "Consider writing 3 specific things you're grateful for today to reinforce positive neural pathways."),

        (["happy", "great", "excited", "joyful", "grateful", "wonderful", "amazing"],
         "That's wonderful! Use this positive energy: write in your gratitude journal, "
         "do something kind for someone else, or plan something you're looking forward to."),

        (["flat", "numb", "blank", "nothing", "empty", "disconnected", "meh"],
         "Emotional flatness sometimes means your nervous system needs gentle stimulation. "
         "Try a new activity — even something small and different from your routine. "
         "A short creative activity or a change of environment can gently lift energy."),
    ]

    for keywords, suggestion in mood_map:
        if any(kw in mood_lower for kw in keywords):
            return suggestion

    return ("Take a few quiet minutes for yourself. "
            "Light stretching, a warm drink, or stepping outside can all shift your state gently.")


# Register LangChain tools
tools = [
    Tool(
        name="log_mood_entry",
        func=log_mood_entry,
        description=(
            "Use this to log the user's mood or emotional check-in to a file. "
            "Input should be a brief natural-language summary of what the user shared about their feelings."
        )
    ),
    Tool(
        name="suggest_activity",
        func=suggest_activity,
        description=(
            "Use this to get an evidence-based self-care activity recommendation based on the user's mood. "
            "Input should be the emotional state or mood the user expressed (e.g., 'anxious', 'tired and sad', 'happy')."
        )
    ),
]
