"""Language detection, UI strings, and text normalization.

Scheme Saathi supports English (en), Hindi (hi), and Telugu (te).
Detection is script-based: Devanagari -> hi, Telugu -> te, otherwise en.
Code-mixed input ("मेरा aadhaar खो गया") is handled downstream by the
retrieval index, which carries romanized keywords for every scheme.
"""

import re
import unicodedata

LANGS = ("en", "hi", "te")

_DEVANAGARI = re.compile(r"[ऀ-ॿ]")
_TELUGU = re.compile(r"[ఀ-౿]")


def detect_lang(text: str, default: str = "en") -> str:
    """Pick the language whose script dominates the message.

    A single Hindi word inside an English sentence should still flip the
    reply to Hindi — rural users code-mix constantly and the Indic script
    is the stronger signal of preferred reply language.
    """
    hi = len(_DEVANAGARI.findall(text))
    te = len(_TELUGU.findall(text))
    if te > hi and te > 0:
        return "te"
    if hi > 0:
        return "hi"
    return default


def normalize(text: str) -> list[str]:
    """Tokenize for retrieval: lowercase, strip punctuation/diacritics."""
    text = unicodedata.normalize("NFC", text.lower())
    text = re.sub(r"[^\wऀ-ॿఀ-౿]+", " ", text)
    return [t for t in text.split() if t]


# ---------------------------------------------------------------------------
# UI strings. Numbered menus work identically on WhatsApp, SMS, and web.
# Keep every message short: low-end phones, 2G data, low literacy.
# ---------------------------------------------------------------------------

STRINGS: dict[str, dict[str, str]] = {
    "choose_lang": {
        "en": "Welcome to Scheme Saathi 🙏\nMain kis bhasha mein baat karun? / Choose language:\n1. English\n2. हिन्दी\n3. తెలుగు",
        "hi": "Scheme Saathi में स्वागत है 🙏\nभाषा चुनें:\n1. English\n2. हिन्दी\n3. తెలుగు",
        "te": "Scheme Saathiకి స్వాగతం 🙏\nభాష ఎంచుకోండి:\n1. English\n2. हिन्दी\n3. తెలుగు",
    },
    "menu": {
        "en": "What would you like to do?\n1. Find schemes for ME (6 quick questions)\n2. See all schemes\n3. Ask a question\n4. Change language\n\nReply with a number. Send 0 anytime for this menu.",
        "hi": "आप क्या करना चाहेंगे?\n1. मेरे लिए योजनाएँ खोजें (6 छोटे सवाल)\n2. सभी योजनाएँ देखें\n3. सवाल पूछें\n4. भाषा बदलें\n\nनंबर भेजें। मेनू के लिए कभी भी 0 भेजें।",
        "te": "మీరు ఏమి చేయాలనుకుంటున్నారు?\n1. నాకు తగిన పథకాలు వెతకండి (6 చిన్న ప్రశ్నలు)\n2. అన్ని పథకాలు చూడండి\n3. ప్రశ్న అడగండి\n4. భాష మార్చండి\n\nనంబరు పంపండి. మెనూ కోసం ఎప్పుడైనా 0 పంపండి.",
    },
    "q_age": {
        "en": "Q1/6 — What is your age? (type a number, e.g. 35)",
        "hi": "प्रश्न 1/6 — आपकी उम्र क्या है? (संख्या लिखें, जैसे 35)",
        "te": "ప్రశ్న 1/6 — మీ వయసు ఎంత? (సంఖ్య రాయండి, ఉదా. 35)",
    },
    "q_gender": {
        "en": "Q2/6 — Your gender?\n1. Male\n2. Female\n3. Other",
        "hi": "प्रश्न 2/6 — आप:\n1. पुरुष\n2. महिला\n3. अन्य",
        "te": "ప్రశ్న 2/6 — మీరు:\n1. పురుషుడు\n2. మహిళ\n3. ఇతరులు",
    },
    "q_occupation": {
        "en": "Q3/6 — What is your main work?\n1. Farmer (own land)\n2. Farm labourer / daily-wage\n3. Street vendor / small shop\n4. Driver / delivery / gig work\n5. Homemaker\n6. Other",
        "hi": "प्रश्न 3/6 — आपका मुख्य काम क्या है?\n1. किसान (अपनी ज़मीन)\n2. खेत मज़दूर / दिहाड़ी\n3. रेहड़ी-पटरी / छोटी दुकान\n4. ड्राइवर / डिलीवरी / गिग काम\n5. गृहिणी\n6. अन्य",
        "te": "ప్రశ్న 3/6 — మీ ప్రధాన పని ఏమిటి?\n1. రైతు (సొంత భూమి)\n2. వ్యవసాయ కూలీ / దినసరి కూలీ\n3. వీధి వ్యాపారం / చిన్న దుకాణం\n4. డ్రైవర్ / డెలివరీ / గిగ్ పని\n5. గృహిణి\n6. ఇతరం",
    },
    "q_income": {
        "en": "Q4/6 — Your family's monthly income?\n1. Below ₹10,000\n2. ₹10,000-15,000\n3. ₹15,000-25,000\n4. Above ₹25,000",
        "hi": "प्रश्न 4/6 — परिवार की मासिक आय?\n1. ₹10,000 से कम\n2. ₹10,000-15,000\n3. ₹15,000-25,000\n4. ₹25,000 से अधिक",
        "te": "ప్రశ్న 4/6 — కుటుంబ నెలవారీ ఆదాయం?\n1. ₹10,000 కంటే తక్కువ\n2. ₹10,000-15,000\n3. ₹15,000-25,000\n4. ₹25,000 కంటే ఎక్కువ",
    },
    "q_household": {
        "en": "Q5/6 — Which of these apply to your family? (send numbers, e.g. 1 3)\n1. House is kutcha / no own house\n2. No LPG gas connection\n3. No bank account\n4. Daughter below 10 years\n5. Pregnant woman or baby under 1 year at home\n6. None of these",
        "hi": "प्रश्न 5/6 — आपके परिवार पर क्या लागू होता है? (नंबर भेजें, जैसे 1 3)\n1. कच्चा मकान / अपना घर नहीं\n2. गैस (LPG) कनेक्शन नहीं\n3. बैंक खाता नहीं\n4. 10 साल से छोटी बेटी\n5. घर में गर्भवती महिला या 1 साल से छोटा बच्चा\n6. इनमें से कोई नहीं",
        "te": "ప్రశ్న 5/6 — మీ కుటుంబానికి ఏవి వర్తిస్తాయి? (నంబర్లు పంపండి, ఉదా. 1 3)\n1. పూరి ఇల్లు / సొంత ఇల్లు లేదు\n2. గ్యాస్ (LPG) కనెక్షన్ లేదు\n3. బ్యాంకు ఖాతా లేదు\n4. 10 ఏళ్లలోపు కూతురు\n5. ఇంట్లో గర్భిణి లేదా ఏడాదిలోపు పాప\n6. ఇవేవీ కాదు",
    },
    "q_tax": {
        "en": "Q6/6 — Does anyone in your family pay income tax or hold a government job?\n1. Yes\n2. No",
        "hi": "प्रश्न 6/6 — क्या परिवार में कोई इनकम टैक्स देता है या सरकारी नौकरी में है?\n1. हाँ\n2. नहीं",
        "te": "ప్రశ్న 6/6 — మీ కుటుంబంలో ఎవరైనా ఆదాయపు పన్ను కడతారా లేదా ప్రభుత్వ ఉద్యోగంలో ఉన్నారా?\n1. అవును\n2. లేదు",
    },
    "results_header": {
        "en": "Based on your answers, you may be eligible for:",
        "hi": "आपके जवाबों के आधार पर, आप इन योजनाओं के पात्र हो सकते हैं:",
        "te": "మీ సమాధానాల ఆధారంగా, మీరు ఈ పథకాలకు అర్హులు కావచ్చు:",
    },
    "results_footer": {
        "en": "Send a number for details + documents.\n0 = menu",
        "hi": "विवरण + दस्तावेज़ों के लिए नंबर भेजें।\n0 = मेनू",
        "te": "వివరాలు + పత్రాల కోసం నంబరు పంపండి.\n0 = మెనూ",
    },
    "no_results": {
        "en": "I could not confirm a scheme from these answers, but rules change often. Please visit your nearest CSC (Common Service Centre) or Gram Panchayat with your Aadhaar to check in person.\n0 = menu",
        "hi": "इन जवाबों से कोई योजना पक्की नहीं हुई, लेकिन नियम बदलते रहते हैं। कृपया आधार लेकर नज़दीकी CSC या ग्राम पंचायत पर जाकर पता करें।\n0 = मेनू",
        "te": "ఈ సమాధానాలతో పథకం నిర్ధారించలేకపోయాను, కానీ నియమాలు మారుతుంటాయి. దయచేసి ఆధార్‌తో దగ్గరి CSC లేదా గ్రామ పంచాయతీకి వెళ్లి కనుక్కోండి.\n0 = మెనూ",
    },
    "tag_likely": {"en": "high chance", "hi": "अधिक संभावना", "te": "ఎక్కువ అవకాశం"},
    "tag_possible": {"en": "check", "hi": "जाँचें", "te": "చూడండి"},
    "detail_menu": {
        "en": "1. Documents needed (checklist)\n2. How to apply\n9. Back\n0 = menu",
        "hi": "1. ज़रूरी दस्तावेज़ (सूची)\n2. आवेदन कैसे करें\n9. वापस\n0 = मेनू",
        "te": "1. కావాల్సిన పత్రాలు (జాబితా)\n2. ఎలా దరఖాస్తు చేయాలి\n9. వెనక్కి\n0 = మెనూ",
    },
    "browse_header": {
        "en": "All schemes — send a number for details:",
        "hi": "सभी योजनाएँ — विवरण के लिए नंबर भेजें:",
        "te": "అన్ని పథకాలు — వివరాల కోసం నంబరు పంపండి:",
    },
    "ask_hint": {
        "en": "Type your question in your own words (any language). Example: \"kisan paisa kab aayega?\"\n0 = menu",
        "hi": "अपना सवाल अपने शब्दों में लिखें (किसी भी भाषा में)। जैसे: \"मेरा आधार खो गया\"\n0 = मेनू",
        "te": "మీ ప్రశ్నను మీ మాటల్లో రాయండి (ఏ భాషలోనైనా). ఉదా: \"పెన్షన్ ఎలా వస్తుంది?\"\n0 = మెనూ",
    },
    "fallback_unknown": {
        "en": "Sorry, I don't have verified information about that. I only answer from the official scheme database, so I won't guess. Please ask at your nearest CSC or Gram Panchayat, or try asking about: farming money, health card, housing, gas, pension, bank account, girl-child savings, maternity benefit, street-vendor loan, job guarantee.\n0 = menu",
        "hi": "माफ़ कीजिए, इस बारे में मेरे पास पक्की जानकारी नहीं है। मैं सिर्फ़ आधिकारिक योजना डेटाबेस से जवाब देता हूँ, अंदाज़ा नहीं लगाता। कृपया नज़दीकी CSC या ग्राम पंचायत पर पूछें, या इनके बारे में पूछें: किसान पैसा, इलाज कार्ड, घर, गैस, पेंशन, बैंक खाता, बेटी की बचत, मातृत्व लाभ, रेहड़ी कर्ज़, काम की गारंटी।\n0 = मेनू",
        "te": "క్షమించండి, దీని గురించి నా దగ్గర నిర్ధారిత సమాచారం లేదు. నేను అధికారిక పథకాల డేటాబేస్ నుంచి మాత్రమే జవాబిస్తాను, ఊహించి చెప్పను. దయచేసి దగ్గరి CSC లేదా గ్రామ పంచాయతీలో అడగండి, లేదా వీటి గురించి అడగండి: రైతు డబ్బు, ఆరోగ్య కార్డు, ఇల్లు, గ్యాస్, పెన్షన్, బ్యాంకు ఖాతా, ఆడపిల్ల పొదుపు, ప్రసూతి సాయం, వీధి వ్యాపార రుణం, పని హామీ.\n0 = మెనూ",
    },
    "invalid": {
        "en": "Please reply with one of the numbers shown. Send 0 for the menu.",
        "hi": "कृपया दिखाए गए नंबरों में से एक भेजें। मेनू के लिए 0 भेजें।",
        "te": "దయచేసి చూపిన నంబర్లలో ఒకటి పంపండి. మెనూ కోసం 0 పంపండి.",
    },
    "invalid_age": {
        "en": "Please send your age as a number between 1 and 120 (e.g. 35).",
        "hi": "कृपया उम्र 1 से 120 के बीच की संख्या में भेजें (जैसे 35)।",
        "te": "దయచేసి వయసు 1 నుంచి 120 మధ్య సంఖ్యగా పంపండి (ఉదా. 35).",
    },
    "docs_header": {
        "en": "Documents needed for",
        "hi": "ज़रूरी दस्तावेज़ —",
        "te": "కావాల్సిన పత్రాలు —",
    },
    "apply_header": {
        "en": "How to apply —",
        "hi": "आवेदन कैसे करें —",
        "te": "ఎలా దరఖాస్తు చేయాలి —",
    },
    "helpline_label": {"en": "Helpline", "hi": "हेल्पलाइन", "te": "హెల్ప్‌లైన్"},
    "more_info_label": {"en": "Official site", "hi": "आधिकारिक साइट", "te": "అధికారిక సైట్"},
    "source_label": {"en": "Source", "hi": "स्रोत", "te": "మూలం"},
    "answer_followup": {
        "en": "Ask another question, or send 0 for the menu.",
        "hi": "और सवाल पूछें, या मेनू के लिए 0 भेजें।",
        "te": "మరో ప్రశ్న అడగండి, లేదా మెనూ కోసం 0 పంపండి.",
    },
}


def t(key: str, lang: str) -> str:
    """Look up a UI string; falls back to English."""
    entry = STRINGS[key]
    return entry.get(lang, entry["en"])
