"""Document checklists: the artifact a user carries to the CSC.

Generated as plain text so the same content can be (a) shown in chat,
(b) downloaded from /checklist/{scheme_id}.txt, and (c) sent as ordinary
SMS segments for users with no data balance.
"""

from .i18n import t

# Concatenated SMS segments carry 153 GSM-7 chars each. Indic scripts use
# UCS-2 (67 chars/segment), but Indian telcos bill per 160-char logical SMS;
# we chunk conservatively at 150 visible chars so each part stands alone.
SMS_CHUNK = 150


def build_checklist(scheme: dict, lang: str, disclaimer: str) -> str:
    name = scheme["name"].get(lang, scheme["name"]["en"])
    lines = [f"{t('docs_header', lang)} {name}:"]
    for i, doc in enumerate(scheme["documents"], 1):
        lines.append(f"{i}. {doc.get(lang, doc['en'])}")
    lines.append("")
    lines.append(f"{t('apply_header', lang)} {scheme['how_to_apply'].get(lang, scheme['how_to_apply']['en'])}")
    lines.append(f"{t('helpline_label', lang)}: {scheme['helpline']}")
    lines.append(f"{t('more_info_label', lang)}: {scheme['official_url']}")
    lines.append("")
    lines.append(disclaimer)
    return "\n".join(lines)


def chunk_for_sms(text: str, limit: int = SMS_CHUNK) -> list[str]:
    """Split text into self-contained SMS parts with (i/n) markers."""
    words = text.replace("\n", " \n").split(" ")
    parts: list[str] = []
    current = ""
    # Reserve room for the "(i/n) " prefix.
    budget = limit - 7
    for word in words:
        candidate = (current + " " + word).strip() if current else word
        if len(candidate) > budget and current:
            parts.append(current.strip())
            current = word
        else:
            current = candidate
    if current.strip():
        parts.append(current.strip())
    total = len(parts)
    if total == 1:
        return [parts[0].replace(" \n", "\n")]
    return [
        f"({i}/{total}) {p.replace(' \n', chr(10))}" for i, p in enumerate(parts, 1)
    ]
