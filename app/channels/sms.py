"""Plain-SMS adapter for users with no data balance (the offline fallback).

Same conversation engine, but replies are chunked into <=150-char parts with
(i/n) markers so multi-part answers survive operators that don't support
concatenated SMS.
"""

from xml.sax.saxutils import escape

from ..core.checklist import chunk_for_sms


def twiml_sms_reply(text: str) -> str:
    parts = chunk_for_sms(text)
    messages = "".join(f"<Message>{escape(p)}</Message>" for p in parts)
    return f'<?xml version="1.0" encoding="UTF-8"?><Response>{messages}</Response>'
