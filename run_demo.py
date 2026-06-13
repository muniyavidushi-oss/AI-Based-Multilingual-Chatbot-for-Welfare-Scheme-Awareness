"""Scripted demo — runs a full conversation against the engine directly
(no server needed). Useful for the submission video.

    python3 run_demo.py          # Hindi farmer persona
    python3 run_demo.py te       # Telugu
"""

import sys

from app.core.engine import ChatEngine
from app.sessions import Session

SCRIPTS = {
    "hi": [
        "hi", "2",                 # choose Hindi
        "1",                       # find schemes for me
        "45", "1", "1", "1", "1", "2",   # farmer persona answers
        "1",                       # open top result (PM-KISAN)
        "1",                       # document checklist
        "0",                       # menu
        "3",                       # ask a question
        "मेरा aadhaar खो गया",      # code-mixed FAQ
        "गैस कनेक्शन कैसे मिलेगा",   # grounded retrieval answer
        "aaj ka cricket score",    # honest fallback
    ],
    "te": [
        "నమస్తే",                  # script detection -> Telugu menu
        "1",
        "32", "2", "5", "1", "2 4 5", "2",  # woman head-of-household
        "3",                       # PMMVY detail
        "1",                       # checklist
        "0", "3",
        "ఇల్లు కట్టుకోవడానికి సాయం ఎలా వస్తుంది",
    ],
}


def main() -> None:
    lang = sys.argv[1] if len(sys.argv) > 1 else "hi"
    engine = ChatEngine()
    session = Session(id="demo")
    total = 0
    for msg in SCRIPTS.get(lang, SCRIPTS["hi"]):
        print(f"\n\033[92m👤 {msg}\033[0m")
        reply = engine.handle(session, msg)
        size = len(reply.encode("utf-8"))
        total += size
        print(f"\033[96m🤖 {reply}\033[0m")
        print(f"   \033[90m[{size} B]\033[0m")
    print(f"\n\033[1mSession total: {total:,} bytes "
          f"({total/1024:.1f} KB) — 2G friendly.\033[0m")


if __name__ == "__main__":
    main()
