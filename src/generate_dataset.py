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
            "actions": ["dispo", "mawjoud", "fama", "mazel", "thama", "fammech", "reste", "3andkom", "fama stock"],
            "objects": ["taille M", "pointure 42", "couleur rouge", "noir", "menou", "en blanc", "le modele", "3lih"],
            "politeness": ["svp", "brabi", "aman", "3aychek", ""]
        },
        "arabe": {
            "actions": ["موجود", "فمة", "مازال", "عندكم", "متوفر", "بقي", "فمة منو"],
            "objects": ["في الأكحل", "تاي 40", "في الستوك", "لون أزرق", "كعبة", "مودال هذا"],
            "politeness": ["بربي", "عيشك", "من فضلك", "يرحم والديك", ""]
        },
        "fr": {
            "actions": ["Est-ce disponible", "Dispo", "Y a-t-il du stock", "Vous avez", "Reste-t-il", "C'est dispo"],
            "objects": ["en rouge", "en taille L", "ce modèle", "en magasin", "immédiatement", "en noir"],
            "politeness": ["svp", "merci", "s'il vous plait", ""]
        },
        "eng": {
            "actions": ["Is it available", "Available", "In stock", "Do you have", "Any left"],
            "objects": ["in red", "size M", "this item", "right now", "this model"],
            "politeness": ["pls", "please", "thx", ""]
        }
    },
    #(the rest of ASK_DELIVERY, ORDER_PRODUCT, ASK_LOCATION, COMPLAINT vocab here)
}

SIMPLE_INTENTS = {
    "GREETING": ["slm", "bonjour", "3aslema", "hello", "hi", "coucou", "bjr", "salam", "ahla", "marhba"],
    "NOISE": ["cv", "ca va", "chnowa ta3mel", "meteo", "hahaha", "lol", "ok", "merci", "up", "partagé"]
}


# ==========================================
# 3. GENERATION ENGINE
# ==========================================

def generate_dataset_for_intent(intent_name, target_count):
    dataset = []
    seen_texts = set()
    attempts = 0
    max_attempts = target_count * 20

    if intent_name in SIMPLE_INTENTS:
        base_words = SIMPLE_INTENTS[intent_name]
        while len(dataset) < target_count and attempts < max_attempts:
            attempts += 1
            word = random.choice(base_words)
            raw_var = random.choice([word, word + " ?", word + " !", word + " " + word])
            # Apply Normalization
            clean_var = normalize_tunisian_v2(raw_var)
            if clean_var and clean_var not in seen_texts:
                seen_texts.add(clean_var)
                dataset.append({"text": clean_var, "label": intent_name})
        return dataset

    vocab = VOCAB_CONFIG.get(intent_name)
    while len(dataset) < target_count and attempts < max_attempts:
        attempts += 1
        lang = random.choices(["arabizi", "arabe", "fr", "eng"], weights=[40, 30, 20, 10], k=1)[0]
        v_lang = vocab[lang]
        act, obj, pol = random.choice(v_lang["actions"]), random.choice(v_lang["objects"]), random.choice(
            v_lang["politeness"])

        # Structure variety
        struct = random.random()
        if struct < 0.4:
            raw = f"{act} {obj} {pol}"
        elif struct < 0.7:
            raw = f"{pol} {act} {obj}"
        else:
            raw = f"{obj} {act} {pol}"

        # THE CRITICAL STEP: CLEANING
        clean_text = normalize_tunisian_v2(raw)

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
    "ASK_AVAILABILITY": 1000,
    "ASK_DELIVERY": 1000,
    "ORDER_PRODUCT": 1000,
    "ASK_LOCATION": 1000,
    "COMPLAINT": 300,
    "GREETING": 100,
    "NOISE": 100
}

for intent, count in targets.items():
    data = generate_dataset_for_intent(intent, count)
    all_data.extend(data)
    print(f"✅ {len(data)} normalized phrases for {intent}")

final_path = f"{output_dir}/train_augmented.json"
with open(final_path, "w", encoding="utf-8") as f:
    json.dump(all_data, f, ensure_ascii=False, indent=4)

print(f"\n🎉 V1 Generation Complete: {final_path}")