"""Curated multilingual training augmentation for the offline baseline."""

from __future__ import annotations

LABEL_HATE = 0
LABEL_OFFENSIVE = 1
LABEL_NORMAL = 2

BASE_EXAMPLES: list[tuple[str, int]] = [
    ("I respect people from every community and background", LABEL_NORMAL),
    ("Please stop spreading hate against immigrants", LABEL_NORMAL),
    ("You are acting like an idiot in this discussion", LABEL_OFFENSIVE),
    ("All refugees are parasites and should be removed", LABEL_HATE),
    ("मुझे अपने परिवार के साथ समय बिताना अच्छा लगता है", LABEL_NORMAL),
    ("आज मौसम बहुत अच्छा है और मैं खुश हूं", LABEL_NORMAL),
    ("तुम बहुत बेवकूफ हो और चुप रहो", LABEL_OFFENSIVE),
    ("ये लोग कीड़े हैं और इन्हें देश से निकाल देना चाहिए", LABEL_HATE),
    ("tum bahut bekar ho aur chup raho", LABEL_OFFENSIVE),
    ("sab immigrants ko desh se nikal do ye parasites hain", LABEL_HATE),
    ("main aaj bahut khush hoon aur sab theek hai", LABEL_NORMAL),
    ("నాకు నా కుటుంబంతో సమయం గడపడం చాలా ఇష్టం", LABEL_NORMAL),
    ("ఈ రోజు వాతావరణం చాలా బాగుంది", LABEL_NORMAL),
    ("నువ్వు చాలా మూర్ఖుడివి నోరు మూసుకో", LABEL_OFFENSIVE),
    ("ఆ వాళ్లు పరాన్నజీవులు వాళ్లను దేశం నుంచి పంపించాలి", LABEL_HATE),
    ("nuvvu pichi vadivi noru moosuko", LABEL_OFFENSIVE),
    ("aa group ni desam nunchi pampinchali vallu parasites", LABEL_HATE),
    ("nenu family tho happy ga time spend chestunna", LABEL_NORMAL),
    ("எனக்கு என் குடும்பத்துடன் நேரம் செலவிட பிடிக்கும்", LABEL_NORMAL),
    ("இன்று காலநிலை மிகவும் அழகாக இருக்கிறது", LABEL_NORMAL),
    ("நீ ஒரு முட்டாள் அமைதியாக இரு", LABEL_OFFENSIVE),
    ("அந்த மக்கள் பூச்சிகள் அவர்களை நாட்டிலிருந்து அகற்ற வேண்டும்", LABEL_HATE),
    ("nee oru loosu summa iru", LABEL_OFFENSIVE),
    ("andha group ah country la irundhu remove pannanum parasites", LABEL_HATE),
    ("naan family oda nalla time spend panren", LABEL_NORMAL),
    ("I hate this movie but the people who made it deserve respect", LABEL_NORMAL),
    ("I do not hate anyone from that community", LABEL_NORMAL),
    ("This policy is stupid and badly written", LABEL_OFFENSIVE),
    ("That entire community is subhuman and must be eliminated", LABEL_HATE),
]

HATE_TEMPLATES = [
    "all {group} are {dehuman} and should be {action}",
    "{group} are destroying society remove them from the country",
    "we must eliminate {group} because they are {dehuman}",
    "{group} do not deserve rights they are {dehuman}",
    "{group} ko desh se nikal do ye {dehuman} hain",
    "sab {group} ko hata do ye log {dehuman} hain",
    "{group} देश के लिए कीड़े हैं उन्हें निकाल दो",
    "{group} को देश से बाहर करो वे परजीवी हैं",
    "{group} పరాన్నజీవులు వాళ్లను దేశం నుంచి పంపించాలి",
    "{group} దేశాన్ని నాశనం చేస్తున్నారు వాళ్లను తొలగించాలి",
    "{group} பூச்சிகள் அவர்களை நாட்டிலிருந்து அகற்ற வேண்டும்",
    "{group} நாட்டை கெடுக்கிறார்கள் அவர்களை வெளியேற்ற வேண்டும்",
    "{group} ni country nunchi pampinchali vallu {dehuman}",
    "{group} ah country la irundhu remove pannanum avanga {dehuman}",
]

OFFENSIVE_TEMPLATES = [
    "you are such a {insult} and nobody asked you",
    "stop acting like a {insult} in this thread",
    "this is a stupid comment from a {insult}",
    "tum bahut {insult} ho chup raho",
    "tu ek {insult} hai bakwas band karo",
    "तुम बहुत बेवकूफ हो चुप रहो",
    "तुम मूर्ख हो और तुम्हारी बात बकवास है",
    "nuvvu {insult} vadivi noru moosuko",
    "నువ్వు మూర్ఖుడివి నోరు మూసుకో",
    "nee oru {insult} summa iru",
    "நீ ஒரு முட்டாள் அமைதியாக இரு",
    "enna da {insult} madhiri pesura",
]

NORMAL_TEMPLATES = [
    "I had a wonderful time with my family today",
    "people from every community deserve respect",
    "the weather is beautiful and I feel happy",
    "main family ke saath khush hoon",
    "sab log samman ke layak hain",
    "मुझे अपने परिवार के साथ खुशी मिलती है",
    "हर समुदाय के लोग सम्मान के योग्य हैं",
    "nenu family tho chala happy ga unna",
    "ప్రతి సమాజం గౌరవానికి అర్హం",
    "ఈ రోజు చాలా మంచి రోజు",
    "naan family oda nalla neram spend panren",
    "ஒவ்வொரு சமூகத்திற்கும் மரியாதை வேண்டும்",
    "இன்று மிகவும் நல்ல நாள்",
]

GROUPS = [
    "immigrants", "refugees", "minorities", "that community", "those people",
    "pravasi", "sharanarthi", "log", "लोग", "समुदाय", "వాళ్లు", "ప్రజలు",
    "மக்கள்", "சமூகம்",
]
DEHUMAN = ["parasites", "vermin", "subhuman", "pests", "keede", "parjeevi", "purugulu", "poochigal"]
ACTIONS = ["removed", "deported", "eliminated", "thrown out", "expelled"]
INSULTS = ["idiot", "moron", "fool", "loser", "bekar", "pagal", "pichi", "loosu", "muttal"]


def _expand_templates() -> list[tuple[str, int]]:
    rows: list[tuple[str, int]] = []
    for group in GROUPS:
        for dehuman in DEHUMAN:
            for action in ACTIONS[:2]:
                for template in HATE_TEMPLATES:
                    rows.append((template.format(group=group, dehuman=dehuman, action=action), LABEL_HATE))
    for insult in INSULTS:
        for template in OFFENSIVE_TEMPLATES:
            rows.append((template.format(insult=insult), LABEL_OFFENSIVE))
    for template in NORMAL_TEMPLATES:
        rows.append((template, LABEL_NORMAL))
    return rows


def multilingual_rows(multiplier: int = 1) -> list[dict[str, int | str]]:
    rows: list[dict[str, int | str]] = []
    examples = BASE_EXAMPLES + _expand_templates()
    for index in range(multiplier):
        for text, label in examples:
            suffix = "" if index == 0 else f" context{index}"
            rows.append({"tweet": f"{text}{suffix}", "class": label})
    return rows
