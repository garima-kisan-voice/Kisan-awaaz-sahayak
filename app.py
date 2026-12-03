"""
Kisan Awaaz Sahayak - Prototype Model (app.py)
आवाज़-प्रधान ("बोलो और सुनो") कृषि सहायक प्रोटोटाइप
बिना किसी बाहरी API key के चलने योग्य मॉड्यूलर आर्किटेक्चर
"""

from datetime import datetime
import json
import os
import re
from typing import Dict, List, Optional, Tuple


# ==========================================
# 1. मंडी भाव और बाज़ार मांग डेटा (Mandi & Market Data)
# ==========================================

MANDI_MARKET_DATA: Dict[str, Dict[str, Dict[str, object]]] = {
    "गेहूं": {
        "इंदौर मंडी": {
            "min_price": 2350,
            "max_price": 2480,
            "unit": "क्विंटल",
            "demand_score": 90,
            "demand_label": "उच्च",
            "trend": "स्थिर से तेज़",
            "advice": "मांग अच्छी है। फसल साफ़ और सूखी हो तो बिक्री के लिए अच्छा समय है।",
        },
        "भोपाल मंडी": {
            "min_price": 2280,
            "max_price": 2400,
            "unit": "क्विंटल",
            "demand_score": 68,
            "demand_label": "मध्यम",
            "trend": "सामान्य",
            "advice": "भाव औसत हैं। यदि परिवहन खर्च कम पड़े तो ही अभी बेचें, वरना कुछ दिन देखें।",
        },
        "उज्जैन मंडी": {
            "min_price": 2390,
            "max_price": 2510,
            "unit": "क्विंटल",
            "demand_score": 94,
            "demand_label": "बहुत उच्च",
            "trend": "तेज़",
            "advice": "खरीदारों की मांग मज़बूत है। नज़दीकी और भाड़ा जोड़कर लाभ का हिसाब लगाएँ।",
        },
    },
    "सरसों": {
        "जयपुर मंडी": {
            "min_price": 5400,
            "max_price": 5650,
            "unit": "क्विंटल",
            "demand_score": 92,
            "demand_label": "उच्च",
            "trend": "मज़बूत",
            "advice": "तेल मिलों से मांग बनी हुई है। सही भाव मिलने पर चरणबद्ध बिक्री कर सकते हैं।",
        },
        "आगरा मंडी": {
            "min_price": 5250,
            "max_price": 5450,
            "unit": "क्विंटल",
            "demand_score": 70,
            "demand_label": "मध्यम",
            "trend": "उतार-चढ़ाव",
            "advice": "बाज़ार में हल्का उतार-चढ़ाव है। जल्दबाज़ी के बजाय भाव की स्थिति देखें।",
        },
    },
    "सोयाबीन": {
        "इंदौर मंडी": {
            "min_price": 4450,
            "max_price": 4720,
            "unit": "क्विंटल",
            "demand_score": 88,
            "demand_label": "उच्च",
            "trend": "सुधार में",
            "advice": "प्रोसेसिंग मांग ठीक है। नमी 12% से कम हो तो बेहतर भाव मिल सकता है।",
        },
        "देवास मंडी": {
            "min_price": 4380,
            "max_price": 4620,
            "unit": "क्विंटल",
            "demand_score": 74,
            "demand_label": "मध्यम-उच्च",
            "trend": "स्थिर",
            "advice": "आवक संतुलित है। पास की मंडी के भाव से तुलना करके फ़ैसला लें।",
        },
    },
    "धान": {
        "करनाल मंडी": {
            "min_price": 2200,
            "max_price": 2450,
            "unit": "क्विंटल",
            "demand_score": 85,
            "demand_label": "उच्च",
            "trend": "स्थिर",
            "advice": "किस्म और दाने की चमक के अनुसार भाव मिलता है। ग्रेडिंग करके ले जाना लाभदायक है।",
        },
        "रायपुर मंडी": {
            "min_price": 2120,
            "max_price": 2310,
            "unit": "क्विंटल",
            "demand_score": 66,
            "demand_label": "मध्यम",
            "trend": "धीमा",
            "advice": "भंडारण सुविधा हो तो भाव में सुधार का इंतज़ार किया जा सकता है।",
        },
    },
}


# ==========================================
# 2. अन्य कृषि सहायता मॉड्यूल (Advisory Modules)
# ==========================================

ADVISORY_MODULES: Dict[str, Dict[str, str]] = {
    "सिंचाई": {
        "शीर्षक": "सिंचाई सलाह (Irrigation Guide)",
        "सलाह": (
            "फसल की संवेदनशील अवस्था (जैसे बुवाई के बाद, कल्ले फूटते समय या दाना भरते समय) "
            "में नमी बनाए रखें। सुबह या शाम के समय सिंचाई करने से पानी का वाष्पीकरण कम होता है "
            "और उपलब्ध पानी का बेहतर उपयोग होता है।"
        ),
        "जांच_बिंदु": "मिट्टी की ऊपरी 2-3 इंच परत सूखी लगे और मौसम साफ़ हो, तभी सिंचाई करें।",
    },
    "बीज-खाद": {
        "शीर्षक": "बीज एवं खाद मार्गदर्शन (Seeds & Fertilizer)",
        "सलाह": (
            "प्रमाणित और क्षेत्र के अनुकूल बीज ही चुनें। खाद का प्रयोग अंधाधुंध करने के बजाय "
            "फसल की अवस्था और मिट्टी की ज़रूरत के हिसाब से संतुलित मात्रा में करें।"
        ),
        "जांच_बिंदु": "बीज उपचार और बेसल/टॉप-ड्रेसिंग का समय फसल के अनुसार सुनिश्चित करें।",
    },
    "कीट-बीमारी": {
        "शीर्षक": "कीट एवं रोग सुरक्षा (Pest & Disease Care)",
        "सलाह": (
            "खेत के अलग-अलग हिस्सों में पत्तियों के ऊपर और नीचे नियमित रूप से कीट या धब्बों की जांच करें। "
            "शुरुआती लक्षण दिखने पर सही पहचान के बाद ही नियंत्रित उपाय अपनाएँ।"
        ),
        "जांच_बिंदु": "पत्तियों का पीला पड़ना, छेद होना, या फफूंदी के धब्बे दिखें तो तुरंत ध्यान दें।",
    },
    "साधन": {
        "शीर्षक": "कृषि साधन एवं संसाधन (Farm Tools & Equipment)",
        "सलाह": (
            "बुवाई, कटाई या जुताई के समय सही उपकरण चुनने से समय और लागत दोनों बचते हैं। "
            "हर काम के लिए नया यंत्र खरीदने के बजाय ज़रूरत के अनुसार कस्टम हायरिंग/साझा उपयोग पर विचार करें।"
        ),
        "जांच_बिंदु": "सीज़न शुरू होने से पहले यंत्रों की मरम्मत और उपलब्धता पहले से जांच लें।",
    },
}


# ==========================================
# 3. भाषा पहचान व मंडी विश्लेषण इंजन (NLP & Market Engine)
# ==========================================

CROP_ALIASES: Dict[str, List[str]] = {
    "गेहूं": ["गेहूं", "गेंहू", "wheat", "gehu"],
    "सरसों": ["सरसों", "mustard", "sarson", "rai", "राई"],
    "सोयाबीन": ["सोयाबीन", "soybean", "soya", "सोया"],
    "धान": ["धान", "paddy", "rice", "चावल", "dhan"],
}

MODULE_KEYWORDS: Dict[str, List[str]] = {
    "सिंचाई": ["सिंचाई", "पानी", "irrigation", "water", "sinchai"],
    "बीज-खाद": ["बीज", "खाद", "उर्वरक", "seed", "seeds", "fertilizer", "khad", "beej"],
    "कीट-बीमारी": ["कीट", "बीमारी", "रोग", "कीड़ा", "pest", "disease", "keet", "bimari"],
    "साधन": ["साधन", "मशीन", "उपकरण", "ट्रैक्टर", "tool", "tools", "equipment", "sadhan"],
}


def normalize_text(text: str) -> str:
    cleaned = text.strip().lower()
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned


def detect_crop(query: str) -> Optional[str]:
    norm = normalize_text(query)
    for crop, aliases in CROP_ALIASES.items():
        for alias in aliases:
            if alias.lower() in norm:
                return crop
    return None


def detect_mandi(query: str, crop: Optional[str] = None) -> Optional[str]:
    norm = normalize_text(query)
    target_crops = [crop] if crop and crop in MANDI_MARKET_DATA else list(MANDI_MARKET_DATA.keys())
    for c_name in target_crops:
        for mandi_name in MANDI_MARKET_DATA[c_name].keys():
            short_name = mandi_name.replace(" मंडी", "").strip().lower()
            if mandi_name.lower() in norm or short_name in norm:
                return mandi_name
    return None


def detect_module(query: str) -> Optional[str]:
    norm = normalize_text(query)
    for mod_name, keywords in MODULE_KEYWORDS.items():
        for kw in keywords:
            if kw.lower() in norm:
                return mod_name
    return None


def find_best_mandi(crop: str) -> Tuple[Optional[str], Optional[Dict[str, object]]]:
    crop_mandis = MANDI_MARKET_DATA.get(crop)
    if not crop_mandis:
        return None, None
    best_name, best_info = max(
        crop_mandis.items(),
        key=lambda item: int(item[1].get("demand_score", 0)),
    )
    return best_name, best_info


def format_mandi_report(crop: str, selected_mandi: Optional[str] = None) -> str:
    crop_mandis = MANDI_MARKET_DATA.get(crop)
    if not crop_mandis:
        return f"'{crop}' का मंडी डेटा अभी उपलब्ध नहीं है।"

    best_mandi, best_info = find_best_mandi(crop)
    lines: List[str] = [f"📊 मंडी भाव और बाज़ार रिपोर्ट — फसल: {crop}"]

    if selected_mandi and selected_mandi in crop_mandis:
        info = crop_mandis[selected_mandi]
        lines.append(f"• चुनी गई मंडी: {selected_mandi}")
        lines.append(f"• भाव की रेंज: ₹{info['min_price']} - ₹{info['max_price']} प्रति {info['unit']}")
        lines.append(f"• मांग: {info['demand_label']} (रुझान: {info['trend']})")
        lines.append(f"• बिक्री सलाह: {info['advice']}")
    else:
        lines.append("• सभी उपलब्ध मंडियों का भाव:")
        for m_name, info in crop_mandis.items():
            lines.append(
                f"  - {m_name}: ₹{info['min_price']}-₹{info['max_price']}/{info['unit']} "
                f"| मांग: {info['demand_label']}"
            )

    if best_mandi and best_info:
        lines.append(
            f"• सबसे ज़्यादा मांग वाली मंडी: {best_mandi} "
            f"(भाव: ₹{best_info['min_price']}-₹{best_info['max_price']}/{best_info['unit']}, "
            f"मांग: {best_info['demand_label']})"
        )
        if not selected_mandi:
            lines.append(f"• सरल सलाह: {best_info['advice']}")

    return "\n".join(lines)


def format_module_response(module_key: str) -> str:
    mod = ADVISORY_MODULES.get(module_key)
    if not mod:
        return "यह मॉड्यूल अभी उपलब्ध नहीं है।"
    return (
        f"🌱 {mod['शीर्षक']}\n"
        f"• मुख्य मार्गदर्शन: {mod['सलाह']}\n"
        f"• ध्यान रखने योग्य बात: {mod['जांच_बिंदु']}"
    )


# ==========================================
# 4. संवाद प्रबंधन व लॉगिंग (Conversation & History)
# ==========================================

class KisanAssistantEngine:
    def __init__(self, log_file: str = "kisan_session_log.json") -> None:
        self.log_file = log_file
        self.history: List[Dict[str, str]] = []

    def generate_reply(self, user_input: str) -> str:
        text = user_input.strip()
        if not text:
            return "कृपया अपना सवाल बोलें या लिखें—जैसे मंडी भाव, सिंचाई, बीज-खाद, कीट-बीमारी या साधन के बारे में।"

        norm = normalize_text(text)
        if any(word in norm for word in ["मदद", "help", "क्या कर सकते", "features", "मेनू"]):
            available_crops = ", ".join(MANDI_MARKET_DATA.keys())
            available_mods = ", ".join(ADVISORY_MODULES.keys())
            return (
                "🎤 किसान आवाज़ सहायक — उपलब्ध सेवाएं:\n"
                f"1. मंडी भाव व मांग ({available_crops})\n"
                f"2. सहायक मॉड्यूल ({available_mods})\n"
                "उदाहरण: 'इंदौर मंडी में गेहूं का भाव क्या है?' या 'सिंचाई की सलाह बताओ'"
            )

        module_key = detect_module(text)
        crop = detect_crop(text)
        mandi = detect_mandi(text, crop)

        # यदि फसल या मंडी का ज़िक्र है तो मंडी रिपोर्ट दें (और साथ में मॉड्यूल भी हो तो जोड़ दें)
        if crop or mandi:
            target_crop = crop or "गेहूं"
            reply = format_mandi_report(target_crop, mandi)
            if module_key:
                reply += "\n\n" + format_module_response(module_key)
            return reply

        if module_key:
            return format_module_response(module_key)

        return (
            "आपकी बात समझी गई, लेकिन फसल या विषय स्पष्ट नहीं हो पाया।\n"
            "आप पूछ सकते हैं: 'गेहूं की किस मंडी में मांग ज़्यादा है?', 'सरसों का भाव क्या है?', "
            "या 'खाद', 'सिंचाई', 'कीट-बीमारी', 'साधन' से जुड़ा सवाल।"
        )

    def record_turn(self, user_input: str, assistant_reply: str) -> None:
        entry = {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "farmer_input": user_input,
            "assistant_reply": assistant_reply,
        }
        self.history.append(entry)

    def save_log(self) -> str:
        try:
            with open(self.log_file, "w", encoding="utf-8") as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
            return self.log_file
        except OSError:
            return ""


# ==========================================
# 5. आवाज़-प्रधान ("बोलो और सुनो") इंटरफ़ेस
# ==========================================

def speak_response(message: str) -> None:
    """
    'सुनो' (Listen/Output) चरण:
    अभी कंसोल पर साफ़ टेक्स्ट दिखाता है; भविष्य में यहाँ TTS (Text-to-Speech) जोड़ा जा सकता है।
    """
    print("\n--- सहायक का जवाब (सुनो) ---")
    print(message)
    print("----------------------------")


def listen_farmer(prompt_label: str = "बोलें या लिखें (निकास के लिए 'exit' लिखें): ") -> str:
    """
    'बोलो' (Speak/Input) चरण:
    बिना किसी बाहरी निर्भरता के यूज़र इनपुट लेता है।
    """
    try:
        return input(f"\n🎙️ {prompt_label}").strip()
    except (EOFError, KeyboardInterrupt):
        return "exit"


def run_sample_demo(engine: KisanAssistantEngine) -> None:
    sample_queries = [
        "गेहूं की किस मंडी में मांग ज़्यादा है?",
        "सरसों का भाव बताओ",
        "सिंचाई की सलाह क्या है?",
        "कीट-बीमारी से कैसे बचें?",
    ]
    print("=== Kisan Awaaz Sahayak — डेमो रन शुरू ===")
    for q in sample_queries:
        print(f"\n👨‍🌾 किसान (बोला): {q}")
        ans = engine.generate_reply(q)
        speak_response(ans)
        engine.record_turn(q, ans)


def main() -> None:
    engine = KisanAssistantEngine()
    print("नमस्ते! 'Kisan Awaaz Sahayak' प्रोटोटाइप तैयार है (ऑफ़लाइन / बिना API key मोड)।")
    print("संकेत: सीधे सवाल लिखें या डेमो देखने के लिए 'demo' लिखें, बाहर निकलने के लिए 'exit' लिखें।")

    while True:
        user_text = listen_farmer()
        lowered = normalize_text(user_text)

        if lowered in {"exit", "quit", "बंद", "बाहर"}:
            saved_path = engine.save_log()
            closing = "धन्यवाद! आपकी बातचीत सहेज ली गई है। नमस्ते।"
            if saved_path:
                closing += f" (लॉग फ़ाइल: {saved_path})"
            speak_response(closing)
            break

        if lowered == "demo":
            run_sample_demo(engine)
            continue

        reply = engine.generate_reply(user_text)
        speak_response(reply)
        engine.record_turn(user_text, reply)


if __name__ == "__main__":
    main()
  
