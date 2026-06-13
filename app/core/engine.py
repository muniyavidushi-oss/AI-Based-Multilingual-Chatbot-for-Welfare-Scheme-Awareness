"""Conversation state machine.

Channel-agnostic: takes (session, text), returns a plain-text reply that
renders identically on WhatsApp, SMS, and the web demo. All navigation is
numeric (works on a ₹500 keypad phone via SMS); free text is treated as a
question and answered from the scheme database.

States:
    lang -> menu -> elig_age ... elig_tax -> results -> detail
                 -> browse -> detail
                 -> ask
"""

import re

from ..sessions import Session
from . import eligibility
from .checklist import build_checklist
from .faq import match_faq
from .i18n import detect_lang, t
from .llm import ClaudeAnswerer
from .retrieval import SchemeIndex

_GREETINGS = {"hi", "hello", "hey", "start", "namaste", "menu", "नमस्ते", "नमस्कार", "హాయ్", "నమస్తే", "హలో"}

_OCCUPATIONS = {
    "1": "farmer_land",
    "2": "farm_labour",
    "3": "vendor",
    "4": "gig",
    "5": "homemaker",
    "6": "other",
}

_HOUSEHOLD_FLAGS = {
    "1": "kutcha",
    "2": "no_lpg",
    "3": "no_bank",
    "4": "girl_under_10",
    "5": "pregnancy",
}


class ChatEngine:
    def __init__(self, index: SchemeIndex | None = None, answerer: ClaudeAnswerer | None = None):
        self.index = index or SchemeIndex()
        self.answerer = answerer or ClaudeAnswerer()
        self.disclaimer = self.index.db["disclaimer"]

    # ------------------------------------------------------------------ #
    def handle(self, session: Session, text: str) -> str:
        text = (text or "").strip()
        if not text:
            return self._prompt_for_state(session)

        # Auto-switch reply language when the user writes in an Indic script.
        detected = detect_lang(text, default="")
        if detected in ("hi", "te") and session.lang != detected:
            session.lang = detected
            if session.state == "lang":
                session.state = "menu"
                return t("menu", session.lang)

        # First contact: no language chosen yet.
        if session.state == "lang":
            return self._handle_lang(session, text)

        lang = session.lang or "en"

        # Global escapes.
        if text == "0" or text.lower() in ("menu", "main"):
            session.state = "menu"
            return t("menu", lang)
        if text.lower() in _GREETINGS and session.state == "menu":
            return t("menu", lang)

        handler = {
            "menu": self._handle_menu,
            "elig_age": self._handle_age,
            "elig_gender": self._handle_gender,
            "elig_occupation": self._handle_occupation,
            "elig_income": self._handle_income,
            "elig_household": self._handle_household,
            "elig_tax": self._handle_tax,
            "results": self._handle_results,
            "browse": self._handle_browse,
            "detail": self._handle_detail,
            "ask": self._handle_ask,
        }.get(session.state, self._handle_menu)
        return handler(session, text)

    # ------------------------------------------------------------------ #
    def _prompt_for_state(self, session: Session) -> str:
        if session.state == "lang" or not session.lang:
            return t("choose_lang", "en")
        return t("menu", session.lang)

    def _handle_lang(self, session: Session, text: str) -> str:
        choice = {"1": "en", "2": "hi", "3": "te"}.get(text)
        if choice:
            session.lang = choice
            session.state = "menu"
            return t("menu", choice)
        return t("choose_lang", "en")

    def _handle_menu(self, session: Session, text: str) -> str:
        lang = session.lang
        if text == "1":
            session.profile = {}
            session.state = "elig_age"
            return t("q_age", lang)
        if text == "2":
            session.state = "browse"
            return self._render_browse(session)
        if text == "3":
            session.state = "ask"
            return t("ask_hint", lang)
        if text == "4":
            session.state = "lang"
            session.lang = ""
            return t("choose_lang", "en")
        # Free text at the menu = an implicit question.
        if not text.isdigit() and len(text) > 2:
            session.state = "ask"
            return self._handle_ask(session, text)
        return t("invalid", lang)

    # ----------------------------- eligibility flow -------------------- #
    def _handle_age(self, session: Session, text: str) -> str:
        m = re.search(r"\d{1,3}", text)
        if not m or not (1 <= int(m.group()) <= 120):
            return t("invalid_age", session.lang)
        session.profile["age"] = int(m.group())
        session.state = "elig_gender"
        return t("q_gender", session.lang)

    def _handle_gender(self, session: Session, text: str) -> str:
        mapping = {"1": "male", "2": "female", "3": "other"}
        if text not in mapping:
            return t("invalid", session.lang)
        session.profile["gender"] = mapping[text]
        session.state = "elig_occupation"
        return t("q_occupation", session.lang)

    def _handle_occupation(self, session: Session, text: str) -> str:
        if text not in _OCCUPATIONS:
            return t("invalid", session.lang)
        session.profile["occupation"] = _OCCUPATIONS[text]
        session.state = "elig_income"
        return t("q_income", session.lang)

    def _handle_income(self, session: Session, text: str) -> str:
        if text not in ("1", "2", "3", "4"):
            return t("invalid", session.lang)
        session.profile["income_band"] = int(text)
        session.state = "elig_household"
        return t("q_household", session.lang)

    def _handle_household(self, session: Session, text: str) -> str:
        picks = re.findall(r"[1-6]", text)
        if not picks:
            return t("invalid", session.lang)
        flags = set()
        for p in picks:
            if p == "6":
                flags = set()
                break
            flags.add(_HOUSEHOLD_FLAGS[p])
        session.profile["household"] = flags
        session.state = "elig_tax"
        return t("q_tax", session.lang)

    def _handle_tax(self, session: Session, text: str) -> str:
        if text not in ("1", "2"):
            return t("invalid", session.lang)
        session.profile["tax_or_govt"] = text == "1"
        session.results = eligibility.evaluate(session.profile)
        session.state = "results"
        return self._render_results(session)

    def _render_results(self, session: Session) -> str:
        lang = session.lang
        if not session.results:
            session.state = "menu"
            return t("no_results", lang)
        lines = [t("results_header", lang), ""]
        session.option_map = {}
        for i, match in enumerate(session.results[:7], 1):
            scheme = self.index.by_id[match.scheme_id]
            tag = t("tag_likely" if match.confidence == "likely" else "tag_possible", lang)
            marker = "✅" if match.confidence == "likely" else "🔍"
            lines.append(f"{i}. {marker} {scheme['name'].get(lang, scheme['name']['en'])} ({tag})")
            session.option_map[str(i)] = match.scheme_id
        lines += ["", t("results_footer", lang)]
        return "\n".join(lines)

    def _handle_results(self, session: Session, text: str) -> str:
        if text in session.option_map:
            session.current_scheme = session.option_map[text]
            session.state = "detail"
            return self._render_detail(session)
        return t("invalid", session.lang)

    # ----------------------------- browse ------------------------------ #
    def _render_browse(self, session: Session) -> str:
        lang = session.lang
        lines = [t("browse_header", lang), ""]
        session.option_map = {}
        for i, scheme in enumerate(self.index.schemes, 1):
            lines.append(f"{i}. {scheme['name'].get(lang, scheme['name']['en'])}")
            session.option_map[str(i)] = scheme["id"]
        lines += ["", "0 = menu"]
        return "\n".join(lines)

    def _handle_browse(self, session: Session, text: str) -> str:
        if text in session.option_map:
            session.current_scheme = session.option_map[text]
            session.state = "detail"
            return self._render_detail(session)
        return t("invalid", session.lang)

    # ----------------------------- detail ------------------------------ #
    def _render_detail(self, session: Session) -> str:
        lang = session.lang
        s = self.index.by_id[session.current_scheme]
        parts = [
            f"📋 {s['name'].get(lang, s['name']['en'])}",
            "",
            s["summary"].get(lang, s["summary"]["en"]),
            "",
            f"💰 {s['benefit'].get(lang, s['benefit']['en'])}",
            f"ℹ️ {s['not_eligible_note'].get(lang, s['not_eligible_note']['en'])}",
            "",
            t("detail_menu", lang),
        ]
        return "\n".join(parts)

    def _handle_detail(self, session: Session, text: str) -> str:
        lang = session.lang
        s = self.index.by_id[session.current_scheme]
        if text == "1":
            checklist = build_checklist(s, lang, self.disclaimer.get(lang, self.disclaimer["en"]))
            return f"{checklist}\n\n{t('detail_menu', lang)}"
        if text == "2":
            return "\n".join(
                [
                    f"{t('apply_header', lang)} {s['name'].get(lang, s['name']['en'])}",
                    "",
                    s["how_to_apply"].get(lang, s["how_to_apply"]["en"]),
                    f"{t('helpline_label', lang)}: {s['helpline']}",
                    f"{t('more_info_label', lang)}: {s['official_url']}",
                    "",
                    t("detail_menu", lang),
                ]
            )
        if text == "9":
            if session.results:
                session.state = "results"
                return self._render_results(session)
            session.state = "browse"
            return self._render_browse(session)
        return t("invalid", lang)

    # ----------------------------- Q&A --------------------------------- #
    def _handle_ask(self, session: Session, text: str) -> str:
        if text.isdigit():
            return t("invalid", session.lang)
        answer = self.answer_question(text, session.lang)
        return f"{answer}\n\n{t('answer_followup', session.lang)}"

    def answer_question(self, question: str, lang: str) -> str:
        """Grounded answer: curated FAQ -> retrieval (+optional Claude) -> honest fallback."""
        faq = match_faq(question)
        if faq:
            return faq["answer"].get(lang, faq["answer"]["en"])

        hits = self.index.hits(question, top_k=3)
        if not hits:
            return t("fallback_unknown", lang)

        # Try the Claude layer; deterministic summary if unavailable.
        llm_text = self.answerer.answer(question, hits, lang)
        top = hits[0]
        source = f"📌 {t('source_label', lang)}: {top['official_url']} | {t('helpline_label', lang)}: {top['helpline']}"
        if llm_text:
            body = llm_text if top["official_url"] in llm_text else f"{llm_text}\n{source}"
            return body

        s = top
        det = [
            f"📋 {s['name'].get(lang, s['name']['en'])}",
            s["summary"].get(lang, s["summary"]["en"]),
            s["benefit"].get(lang, s["benefit"]["en"]),
            source,
        ]
        if len(hits) > 1:
            other = hits[1]
            det.append(f"➕ {other['name'].get(lang, other['name']['en'])}: {other['summary'].get(lang, other['summary']['en'])}")
        return "\n".join(det)
