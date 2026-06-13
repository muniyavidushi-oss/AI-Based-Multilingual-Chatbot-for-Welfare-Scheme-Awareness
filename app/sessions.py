"""In-memory session store.

One Session per phone number / browser tab. In-memory is right for a pilot
(sessions are tiny and short-lived); swap for Redis/sqlite when deploying
beyond a single process.
"""

import threading
import time
from dataclasses import dataclass, field


@dataclass
class Session:
    id: str
    lang: str = ""          # "" until the user picks/reveals a language
    state: str = "lang"
    profile: dict = field(default_factory=dict)
    option_map: dict = field(default_factory=dict)  # menu number -> scheme id
    current_scheme: str = ""
    results: list = field(default_factory=list)     # list[Match]
    updated_at: float = field(default_factory=time.time)


class SessionStore:
    def __init__(self, ttl_seconds: int = 60 * 60 * 12):
        self._sessions: dict[str, Session] = {}
        self._lock = threading.Lock()
        self._ttl = ttl_seconds

    def get_or_create(self, session_id: str) -> Session:
        now = time.time()
        with self._lock:
            sess = self._sessions.get(session_id)
            if sess is None or now - sess.updated_at > self._ttl:
                sess = Session(id=session_id)
                self._sessions[session_id] = sess
            sess.updated_at = now
            return sess

    def reset(self, session_id: str) -> None:
        with self._lock:
            self._sessions.pop(session_id, None)
