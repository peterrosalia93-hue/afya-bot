import json
import random
from pathlib import Path
from storage import touch_user, get_credit_balance, get_or_create_referral, submit_contribution

BASE_DIR = Path(__file__).resolve().parent
CONTENT_FILE = BASE_DIR / "content_seed.json"

with open(CONTENT_FILE, "r", encoding="utf-8") as f:
    CONTENT = json.load(f)


def pick(section: str) -> str:
    items = CONTENT.get(section, [])
    if not items:
        return "No content available yet."
    return random.choice(items)["body"]


def greeting() -> str:
    return (
        "🛕 *THE SHRINE*\n\n"
        "A WhatsApp-first cultural companion for alignment, stories, symbols, dreams, and wisdom.\n\n"
        "Commands:\n"
        "TODAY, MANTRA, ALIGN, RITES, EVENING\n"
        "STORY, MYTH, WISDOM\n"
        "ORACLE, FULL MOON, NUMEROLOGY\n"
        "DREAM, RIDDLE\n"
        "CREDITS, REFER, REWARDS\n"
        "CONTRIBUTE STORY: your text\n"
        "CONTRIBUTE RIDDLE: your text\n"
        "HELP"
    )


def help_menu() -> str:
    return greeting()


def process_contribution(user_id: str, cmd: str) -> str:
    if not cmd.startswith("CONTRIBUTE "):
        return ""
    body = cmd[len("CONTRIBUTE "):].strip()
    if ":" not in body:
        return "Use format: CONTRIBUTE STORY: your text"
    kind, payload = body.split(":", 1)
    item = submit_contribution(user_id, kind.strip().lower(), payload.strip())
    return (
        f"📝 *CONTRIBUTION RECEIVED*\n\n"
        f"Type: {item['type']}\n"
        f"Status: {item['status']}\n"
        f"Thank you. Contributions are reviewed before rewards are granted."
    )


def process_message(user_id: str, text: str) -> str:
    touch_user(user_id)
    cmd = text.strip().upper()

    contrib = process_contribution(user_id, cmd)
    if contrib:
        return contrib

    commands = {
        "START": greeting,
        "HELP": help_menu,
        "TODAY": lambda: f"🌅 *TODAY*\n\n{pick('alignment')}",
        "MANTRA": lambda: f"🕯️ *MANTRA*\n\n{pick('alignment')}",
        "ALIGN": lambda: "🧭 *ALIGN*\n\nCheck your state across body, mind, spirit, work, and relationships. Where are you most misaligned today?",
        "RITES": lambda: f"🔥 *RITES*\n\n{pick('alignment')}",
        "EVENING": lambda: "🌙 *EVENING*\n\nWhat must be released from today? What lesson should be carried into tomorrow?",
        "STORY": lambda: f"📜 *STORY*\n\n{pick('story')}",
        "MYTH": lambda: f"🐍 *MYTH*\n\n{pick('story')}",
        "WISDOM": lambda: f"🌿 *WISDOM*\n\n{pick('story')}",
        "ORACLE": lambda: f"🔮 *ORACLE*\n\n{pick('oracle')}\n\nInterpretive guidance only — not certainty.",
        "FULL MOON": lambda: f"🌕 *FULL MOON*\n\n{pick('oracle')}",
        "NUMEROLOGY": lambda: f"🔢 *NUMEROLOGY*\n\n{pick('oracle')}",
        "DREAM": lambda: f"💭 *DREAM*\n\n{pick('dreams')}\n\nDream meanings are reflective, not absolute.",
        "RIDDLE": lambda: f"🧩 *RIDDLE*\n\n{pick('play')}",
        "CREDITS": lambda: f"💠 *CREDITS*\n\nYou currently have {get_credit_balance(user_id)} Shrine Credits.",
        "REFER": lambda: f"🤝 *REFER*\n\nYour Shrine referral code is: {get_or_create_referral(user_id)}",
        "REWARDS": lambda: "🎁 *REWARDS*\n\nMVP rewards: referral credits, approved contribution credits, future market discounts.",
    }

    handler = commands.get(cmd)
    if handler:
        return handler()

    return "Unknown command. Send HELP to see available Shrine commands."
