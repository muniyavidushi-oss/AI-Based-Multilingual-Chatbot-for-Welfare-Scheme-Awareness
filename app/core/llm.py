"""Optional Claude layer for free-form Q&A, grounded by retrieval.

Design rules (these answer the PS's "how do you keep the model honest?"):
  * Claude only ever sees scheme records selected by the retrieval index —
    it is instructed to answer strictly from them and to say "I don't know"
    otherwise. The deterministic caller ALSO appends the official source
    URL itself, so every answer carries a citation regardless of the model.
  * If there is no API key, the API errors, or the model refuses, the
    caller falls back to the deterministic summary answer. The bot never
    depends on the LLM to function.

Cost/latency choices: short max_tokens (replies must fit WhatsApp/SMS),
effort "low" (answers are extraction from provided context, not reasoning),
and a cache_control breakpoint on the stable system prompt.
"""

import logging

from .. import config

logger = logging.getLogger(__name__)

_LANG_NAMES = {"en": "English", "hi": "Hindi", "te": "Telugu"}

SYSTEM_PROMPT = """You are Scheme Saathi, a welfare-scheme assistant for rural Indian users on low-end phones.

Strict rules:
1. Answer ONLY from the scheme information provided in the user message. Never use outside knowledge about schemes, amounts, or eligibility.
2. If the provided information does not answer the question, reply exactly that you do not have verified information and advise visiting the nearest Common Service Centre (CSC) or Gram Panchayat.
3. Reply in the language named in the message. Use short, simple sentences a low-literacy user can follow. No markdown, no bullets with symbols other than numbers.
4. Maximum 90 words. This is a low-bandwidth SMS/WhatsApp channel.
5. Mention the scheme name you are answering from. Do not invent helpline numbers or URLs — only repeat ones present in the provided information.
6. Never promise eligibility — say "you may be eligible" and point to where to confirm."""


class ClaudeAnswerer:
    """Lazily-constructed Claude client; safe to instantiate without a key."""

    def __init__(self) -> None:
        self._client = None

    @property
    def enabled(self) -> bool:
        return config.LLM_ENABLED

    def _get_client(self):
        if self._client is None:
            import anthropic

            self._client = anthropic.Anthropic()
        return self._client

    def answer(self, question: str, contexts: list[dict], lang: str) -> str | None:
        """Return a grounded answer, or None so the caller falls back."""
        if not self.enabled:
            return None
        try:
            import anthropic

            blocks = []
            for s in contexts:
                blocks.append(
                    f"SCHEME: {s['name']['en']} / {s['name'].get(lang, '')}\n"
                    f"SUMMARY: {s['summary'].get(lang, s['summary']['en'])}\n"
                    f"BENEFIT: {s['benefit'].get(lang, s['benefit']['en'])}\n"
                    f"WHO IS EXCLUDED: {s['not_eligible_note'].get(lang, s['not_eligible_note']['en'])}\n"
                    f"DOCUMENTS: {'; '.join(d.get(lang, d['en']) for d in s['documents'])}\n"
                    f"HOW TO APPLY: {s['how_to_apply'].get(lang, s['how_to_apply']['en'])}\n"
                    f"HELPLINE: {s['helpline']}\nOFFICIAL URL: {s['official_url']}"
                )
            context_text = "\n\n---\n\n".join(blocks)
            user_msg = (
                f"Reply language: {_LANG_NAMES.get(lang, 'English')}\n\n"
                f"Official scheme information:\n{context_text}\n\n"
                f"User question: {question}"
            )

            client = self._get_client()
            response = client.messages.create(
                model=config.CLAUDE_MODEL,
                max_tokens=config.LLM_MAX_TOKENS,
                thinking={"type": "adaptive"},
                output_config={"effort": "low"},
                system=[
                    {
                        "type": "text",
                        "text": SYSTEM_PROMPT,
                        "cache_control": {"type": "ephemeral"},
                    }
                ],
                messages=[{"role": "user", "content": user_msg}],
            )
            if response.stop_reason == "refusal":
                logger.warning("Claude refused; falling back to deterministic answer")
                return None
            text = next(
                (b.text for b in response.content if b.type == "text"), ""
            ).strip()
            return text or None
        except Exception:
            # Any API problem (auth, rate limit, network) -> deterministic path.
            logger.exception("Claude call failed; falling back")
            return None
