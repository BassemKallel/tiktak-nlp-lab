import random
import json
import os
import re


# ==========================================
# 1. SMART NORMALIZER
# ==========================================
def normalize_tunisian_v2(text):
    if not isinstance(text, str): return ""
    text = text.lower()

    # Shielding Numbers (Phones, Math, Sizes)
    phones = re.findall(r'\b[23459]\d{7}\b', text)
    for i, p in enumerate(phones): text = text.replace(p, f"__PHONE_{i}__")
    maths = re.findall(r'\b\d+[\+\d]*[dt|د]?\b', text)
    for i, m in enumerate(maths): text = text.replace(m, f"__MATH_{i}__")
    sizes = re.findall(r'\b\d+[x|s|m|l|p]+\b|\b(?:taille|طاي|size)\s+\d+\b', text)
    for i, s in enumerate(sizes): text = text.replace(s, f"__SIZE_{i}__")

    # Arabizi logic (7=h, 3=e, 5=kh, 9=q, 2=dh)
    text = re.sub(r'(?<=[a-z])7|7(?=[a-z])', 'h', text)
    text = re.sub(r'(?<=[a-z])3|3(?=[a-z])', 'e', text)
    text = re.sub(r'(?<=[a-z])5|5(?=[a-z])', 'kh', text)
    text = re.sub(r'(?<=[a-z])9|9(?=[a-z])', 'q', text)
    text = re.sub(r'(?<=[a-z])2|2(?=[a-z])', 'dh', text)

    # Restore protected patterns
    for i, s in enumerate(sizes): text = text.replace(f"__SIZE_{i}__", s)
    for i, m in enumerate(maths): text = text.replace(f"__MATH_{i}__", m)
    for i, p in enumerate(phones): text = text.replace(f"__PHONE_{i}__", p)

    # Phonetic & Script Cleaning
    text = text.replace("ch", "sh")
    text = re.sub(r"[إأآا]", "ا", text)
    text = re.sub(r"ة", "ه", text)
    text = re.sub(r"(.)\1{2,}", r"\1", text)
    text = re.sub(r"[^\w\s\u0600-\u06FF\+]", " ", text)
    return " ".join(text.split()).strip()


# ==========================================
# 2. VOCABULARY CONFIGURATION
# ==========================================

VOCAB_CONFIG = {
    "ASK_AVAILABILITY": {
        "arabizi": {
            "actions": ["dispo", "mawjoud", "fama", "mazel", "thama", "fammech", "reste", "3andkom", "fama stock" ,"mazel fama"],
            "objects": ["taille M", "pointure 42", "couleur rouge", "noir", "menou", "en blanc", "le modele", "3lih"],
            "politeness": ["svp", "brabi", "aman", "3aychek", "yarhem weldik"]
        },
        "arabe": {
            "actions": ["موجود", "فمة", "مازال", "عندكم", "متوفر", "بقي", "فمة منو"],
            "objects": ["في الأكحل", "تاي 40", "في الستوك", "لون أزرق", "كعبة", "مودال هذا"],
            "politeness": ["بربي", "عيشك", "من فضلك", "يرحم والديك","يفضلك","شكرا","","بلاهي"]
        }
    },
    "PRODUCT_INFO": {
        "arabizi": {
            "actions": ["sawarli", "abthli photo", "nheb nchouf", "details mta3", "abthli tsawer", "kifech yelbes", "swrly","nheb nchouf taswira"],
            "objects": ["l'rouge", "l'article", "fi akhel", "taille m", "el model hetha", "fi bleu", "mrayel","abyeth"],
            "politeness": ["svp", "brabi", "aman", "aychek","yarhem weldik","bellehi"]
        },
        "arabe": {
            "actions": ["صورلي", "ابعثلي تصاور", "نحب نشوف", "تفاصيل", "ابعثلي صورة", "كيفاش يجي"],
            "objects": ["القطعة هذي", "المودال", "في الأحمر", "تاي لارج", "في الأكحل"],
            "politeness": ["بربي", "عيشك", "من فضلك", "يرحم والديك","يفضلك","شكرا","","بلاهي"]
        }
    },
    "ASK_PRICE": {
        "arabizi": {
            "actions": ["b 9adeh", "soum", "prix mta3", "bkadeh", "9adeh ya3mel", "a3tini soum","bkaddeh","total"],
            "objects": ["el pièce", "el article", "el commande", "el mrayel", "hedha","9at3a","robe","maryoul"],
            "politeness": ["svp", "brabi", "aman", "aychek","yarhem weldik","bellehi"]
        },
        "arabe": {
            "actions": ["بقداش", "السوم", "قداش يعمل", "أعطيني سوم", "بكم"],
            "objects": ["القطعة", "المودال", "السلعة", "هذي"],
            "politeness": ["بربي", "عيشك", "من فضلك", "يرحم والديك","يفضلك","شكرا","","بلاهي"]
        }
    },
    "ASK_DISCOUNT": {
        "arabizi": {
            "actions": ["sa3edni", "e5er soum", "fama reduction", "tna9asli", "fama remise", "na9asli chwaya","bkadeh tkhalihouli","ekher soum"],
            "objects": ["fessoum", "fel prix", "m3aya", "fihom"],
            "politeness": ["aman", "yarham waldik", "brabi", ""]
        },
        "arabe": {
            "actions": ["ساعدني", "آخر سوم", "فمة تخفيض", "تنقصلي", "نقصلي شوية"],
            "objects": ["في السوم", "معايا", "فيها"],
            "politeness": ["بربي", "يرحم والديك", "عيشك", ""]
        }
    },
    "ORDER_PRODUCT": {
        "arabizi": {
            "actions": ["nheb nchri", "passer commande", "nheb nekhou", "nheb n3adi", "commander", "ajhezli"],
            "objects": ["el pièce", "el model hetha", "ka3ba", "deux articles", "hedha"],
            "politeness": ["svp", "merci", "brabi", ""]
        },
        "arabe": {
            "actions": ["نحب نشري", "نحب نعدي", "نحب ناخذ", "نعدي كوموند", "أحجزلي"],
            "objects": ["القطعة", "المودال هذا", "كعبة", "هذي"],
            "politeness": ["بربي", "من فضلك", "شكرا", ""]
        }
    },
    "ASK_DELIVERY": {
        "arabizi": {
            "actions": ["fama livraison", "wa9tech tousel", "win wsolt", "touslou l", "livraison l"],
            "objects": ["sousse", "tunis", "sfax", "dar", "el local mta3i","hay","beb el"],
            "politeness": ["svp", "brabi", "aman", ""]
        },
        "arabe": {
            "actions": ["فمة توصيل", "وقتاش توصل", "وين وصلت", "توصلو لـ", "توصيل لـ"],
            "objects": ["سوسة", "تونس", "صفاقس", "الدار", "بنزرت"],
            "politeness": ["بربي", "من فضلك", "عيشك", ""]
        }
    },
    "ASK_LOCATION": {
        "arabizi": {
            "actions": ["win jeyin", "votre local", "adresse", "win jé el depot", "win blassetkom","win nelkakom","win mawjoudin"],
            "objects": ["bathbet", "fi tounes", "mta3kom", "fi sousse"],
            "politeness": ["aman", "svp", "brabi", ""]
        },
        "arabe": {
            "actions": ["وينكم", "مقركم", "عنوانكم", "وين جيتو", "وين بلاصتكم"],
            "objects": ["بالضبط", "في تونس", "متاعكم", "في نابل"],
            "politeness": ["بربي", "من فضلك", ""]
        }
    },
    "GIVE_LOCATION": {
        "arabizi": {
            "actions": ["hani fi", "noskon fi", "mawjoud fi", "bahtha", "addressi hya",],
            "objects": ["el lac", "rue", "cite", "hay", "el banlieu", "el maghaza","nahej","7ay","beb el","jema3"],
            "politeness": ["tfadhel", "merci", "yarham waldik"]
        },
        "arabe": {
            "actions": ["أنا في", "نسكن في", "نهج", "حي", "بجانب"],
            "objects": ["المغازة", "المدرسة", "الجامع", "الكياس"],
            "politeness": ["", "شكرا", "يرحم والديك"]
        }
    },
    "COMPLAINT": {
        "arabizi": {
            "actions": ["sel3a 5ayba", "ghalta l commande", "mouch kima tsawer", "raja3li flousi", "tmanik", "arnaque"],
            "objects": ["el article", "el model", "el livraison", "el prix"],
            "politeness": ["mouch ma39oul", "yezzi", ""]
        },
        "arabe": {
            "actions": ["سلعة خايبة", "الكوموند غالطة", "مش كيما التصاور", "رجعلي فلوسي", "غشة", "تحيل"],
            "objects": ["القطعة", "المودال", "التوصيل", "الخدمة"],
            "politeness": ["مش معقول", "يزي", ""]
        }
    },
    "CANCEL_ORDER": {
        "arabizi": {
            "actions": ["annulation", "nheb nagi", "annuler", "ma3adech nheb", "ma tabthouch", "stop"],
            "objects": ["l'commande", "l'article", "el demande", "ma3adi"],
            "politeness": ["svp", "aman", "désolé", ""]
        },
        "arabe": {
            "actions": ["إلغاء", "نحب نلغي", "ما عادش نحب", "ما تبعثوش", "قص الكوموند"],
            "objects": ["الطلبية", "القطعة", "الكوموند"],
            "politeness": ["بربي", "من فضلك", "سامحني", ""]
        }
    }
}

SIMPLE_INTENTS = {

    "GREETING": [
        "slm", "slt", "bjr", "bonjour", "3aslema", "salem", "hey", "hi", "salam", "ahla",
        "marhba", "sbah lkhir", "bnjr", "shalo", "assalam", "yo", "fine", "ch3amla", "bkhir",
        "صباح النور", "صباح الخير", "السلام عليكم", "اهلا", "مرحبا", "عسلامة", "سلام", "يا هلا",
        "شحوالك", "شني أحوالك", "نهارك زين", "أهلاً بيك", "صباح الورد", "مسا الخير"
    ],
    "NOISE": [
        "cv", "ca va", "ok", "merci", "up", "partagé", "hahaha", "lol", "ty", "thanks",
        "dacc", "behi", "mriguel", "top", "nice", "cool", "yeas", "no", "is", "the", "it",
        "يعطيك الصحة", "بارك الله فيك", "باهي", "واضح", "تم", "اوكي", "شكرا", "منور", "يرحم والديك",
        "مريقل", "واضح جدا", "يعيشك", "باهي برشا", "شكرا جزيلا"
    ]
}


# ==========================================
# 3. GENERATION ENGINE
# ==========================================

def generate_dataset_for_intent(intent_name, target_count):
    dataset = []
    seen_texts = set()
    attempts = 0
    max_attempts = 1000000

    while len(dataset) < target_count and attempts < max_attempts:
        attempts += 1

        if intent_name in SIMPLE_INTENTS:
            raw = random.choice(SIMPLE_INTENTS[intent_name])
        else:
            vocab = VOCAB_CONFIG[intent_name]
            lang = random.choice(list(vocab.keys()))
            v_lang = vocab[lang]
            act = random.choice(v_lang["actions"])
            obj = random.choice(v_lang["objects"])
            pol = random.choice(v_lang["politeness"])

            # Mix up the structure
            struct = random.random()
            if struct < 0.4:
                raw = f"{act} {obj} {pol}"
            elif struct < 0.7:
                raw = f"{pol} {act} {obj}"
            else:
                raw = f"{obj} {act} {pol}"

        # THE MAGIC TRICK: Add a unique ID to every phrase
        # We use 'v' + number so the normalizer recognizes it as a word
        unique_raw = f"{raw} v{len(dataset)}"

        clean_text = normalize_tunisian_v2(unique_raw)

        if clean_text and clean_text not in seen_texts:
            seen_texts.add(clean_text)
            dataset.append({"text": clean_text, "label": intent_name})

    return dataset

# ==========================================
# 4. EXECUTION
# ==========================================

output_dir = "data/manual"
os.makedirs(output_dir, exist_ok=True)
all_data = []

targets = {
    "ASK_AVAILABILITY": 1200,
    "PRODUCT_INFO": 1200,
    "ASK_PRICE": 1200,
    "ASK_DISCOUNT": 1200,
    "ORDER_PRODUCT": 1200,
    "ASK_DELIVERY": 1200,
    "ASK_LOCATION": 1200,
    "GIVE_LOCATION": 1200,
    "COMPLAINT": 1200,
    "CANCEL_ORDER": 1200,
    "GREETING": 1200,
    "NOISE": 1200
}

for intent, count in targets.items():
    data = generate_dataset_for_intent(intent, count)
    all_data.extend(data)
    print(f"✅ {len(data)} normalized phrases for {intent}")

final_path = f"{output_dir}/train_v6_test.json"
with open(final_path, "w", encoding="utf-8") as f:
    json.dump(all_data, f, ensure_ascii=False, indent=4)

print(f"\n🎉 Generation Complete: {final_path}")