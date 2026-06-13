"""Curated FAQ intents for high-frequency questions that fall OUTSIDE the
scheme database (so retrieval would otherwise honestly say "I don't know").

Each entry carries its own official source. Checked before retrieval.
"""

from .i18n import normalize

FAQS = [
    {
        "id": "aadhaar-lost",
        "triggers": [
            "aadhaar", "aadhar", "adhaar", "adhar", "आधार", "ఆధార్",
        ],
        "context_triggers": [
            "lost", "kho", "खो", "गुम", "kharab", "duplicate", "new",
            "naya", "नया", "download", "पोయింది", "పోయింది", "kotha",
        ],
        "answer": {
            "en": "Lost Aadhaar? Don't worry — your number stays valid. Download a copy free at myaadhaar.uidai.gov.in (needs your registered mobile), or visit the nearest Aadhaar Seva Kendra / CSC with any ID. A printed 'Aadhaar PVC card' costs ₹50. Helpline: 1947 (free).\nSource: https://uidai.gov.in",
            "hi": "आधार खो गया? चिंता न करें — आपका नंबर वैध रहता है। myaadhaar.uidai.gov.in से मुफ़्त कॉपी डाउनलोड करें (रजिस्टर्ड मोबाइल चाहिए), या किसी पहचान पत्र के साथ नज़दीकी आधार सेवा केंद्र / CSC जाएँ। PVC कार्ड ₹50 में बनता है। हेल्पलाइन: 1947 (मुफ़्त)।\nस्रोत: https://uidai.gov.in",
            "te": "ఆధార్ పోయిందా? కంగారు పడకండి — మీ నంబరు చెల్లుబాటులోనే ఉంటుంది. myaadhaar.uidai.gov.in నుంచి ఉచితంగా డౌన్‌లోడ్ చేసుకోండి (రిజిస్టర్డ్ మొబైల్ అవసరం), లేదా గుర్తింపు పత్రంతో దగ్గరి ఆధార్ సేవా కేంద్రం / CSCకి వెళ్లండి. PVC కార్డు ₹50. హెల్ప్‌లైన్: 1947 (ఉచితం).\nమూలం: https://uidai.gov.in",
        },
    },
    {
        "id": "what-is-csc",
        "triggers": ["csc"],
        "context_triggers": ["kya", "what", "क्या", "ఏమిటి", "matlab", "hai"],
        "answer": {
            "en": "A CSC (Common Service Centre / Jan Seva Kendra) is a small government-authorised office in or near your village where an operator helps you apply for schemes, Aadhaar, certificates and more for a small fixed fee. Find yours: locator.csccloud.in\nSource: https://csc.gov.in",
            "hi": "CSC (जन सेवा केंद्र) आपके गाँव में या पास का सरकारी-अधिकृत केंद्र है, जहाँ ऑपरेटर थोड़े से तय शुल्क पर योजनाओं, आधार, प्रमाणपत्रों के आवेदन में मदद करता है। अपना केंद्र खोजें: locator.csccloud.in\nस्रोत: https://csc.gov.in",
            "te": "CSC (కామన్ సర్వీస్ సెంటర్ / జన సేవా కేంద్రం) మీ ఊరిలో లేదా దగ్గరలో ఉండే ప్రభుత్వ గుర్తింపు పొందిన కేంద్రం. చిన్న రుసుముతో పథకాలు, ఆధార్, ధృవపత్రాల దరఖాస్తుల్లో ఆపరేటర్ సాయం చేస్తారు. మీ కేంద్రం: locator.csccloud.in\nమూలం: https://csc.gov.in",
        },
    },
]


def match_faq(query: str) -> dict | None:
    tokens = set(normalize(query))
    raw = query.lower()
    for faq in FAQS:
        trig = any(t in tokens or t in raw for t in faq["triggers"])
        ctx = any(c in tokens or c in raw for c in faq["context_triggers"])
        if trig and ctx:
            return faq
    return None
