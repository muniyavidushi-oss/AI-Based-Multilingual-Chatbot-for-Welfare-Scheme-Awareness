"""Twilio WhatsApp adapter.

Point a Twilio WhatsApp Sandbox (or Meta WhatsApp Business Cloud number via
a thin proxy) at POST /webhook/whatsapp. Twilio sends form-encoded `From`
and `Body`; we reply with TwiML so no outbound API call (or auth token) is
needed for the demo.
"""

from xml.sax.saxutils import escape


def twiml_reply(text: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        f"<Response><Message>{escape(text)}</Message></Response>"
    )
