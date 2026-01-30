import random
import json
import re
import os


# ==========================================
# 1. ADVANCED TUNISIAN NORMALIZER
# ==========================================
def normalize_tunisian(text):
    if not isinstance(text, str): return ""
    text = text.lower()

    # 1. PROTECT PHONE NUMBERS (8 digits starting with 2,4,5,9,3 ) --> Assuring phone number starting with these digits don't get deleted
    phones = re.findall(r'\b[23459]\d{7}\b', text)
    for i, p in enumerate(phones):
        text = text.replace(p, f"__PHONE_{i}__")

    # 2. PROTECT MATH & PRICES (e.g., 35+45+8dt or 33د or 48dt)
    # This regex catches numbers followed by 'dt' or 'د' or containing '+'
    maths = re.findall(r'\b\d+[\+\d]*[dt|د]?\b', text)
    for i, m in enumerate(maths):
        text = text.replace(m, f"__MATH_{i}__")

    # 3. PROTECT CLOTHING SIZES (e.g., taille 38, 2xl, طاي 36)
    sizes = re.findall(r'\b\d+[x|s|m|l|p]+\b|\b(?:taille|طاي|size)\s+\d+\b', text)
    for i, s in enumerate(sizes):
        text = text.replace(s, f"__SIZE_{i}__")

    # 4. SMART ARABIZI MAPPING (Only if touching letters)
    # 7->h, 3->e, 5->kh, 9->q, 2->dh

    text = re.sub(r'(?<=[a-z])7|7(?=[a-z])', 'h', text)
    text = re.sub(r'(?<=[a-z])3|3(?=[a-z])', 'e', text)
    text = re.sub(r'(?<=[a-z])5|5(?=[a-z])', 'kh', text)
    text = re.sub(r'(?<=[a-z])9|9(?=[a-z])', 'q', text)
    text = re.sub(r'(?<=[a-z])2|2(?=[a-z])', 'dh', text)

    # 5. RESTORE PROTECTED TOKENS
    for i, s in enumerate(sizes): text = text.replace(f"__SIZE_{i}__", s)
    for i, m in enumerate(maths): text = text.replace(f"__MATH_{i}__", m)
    for i, p in enumerate(phones): text = text.replace(f"__PHONE_{i}__", p)

    # 6. GENERAL CLEANING
    text = text.replace("ch", "sh")
    text = re.sub(r"[إأآا]", "ا", text)
    text = re.sub(r"ة", "ه", text)
    text = re.sub(r"(.)\1{2,}", r"\1", text)  # Normalize stretching

    # Remove special chars but keep our protected numbers and Arabic
    text = re.sub(r"[^\w\s\u0600-\u06FF\+]", " ", text)

    return " ".join(text.split()).strip()


# --- TESTING From tiktak meta ---
messages = [
    "جبلي كعبة بيضة 54420036",
    "35+45+8dt livraison",
    "blehy 9adeh prix total",
    "fama taille 40 dispo ?",
    "انحب نشري xl",
    "samia saâfi min gabes 29056641",
    "عنا عرض في المراول واحد ب 33د زوز 59د و تلاثة ب 83د متفوتش الفرصة 📣",
    "36",
    "nn dispo 42",
    "ok 3adili",
    "نحب نشري 4",
    "fama taille l",
    "khdhit collier le 2 janvier",
    "3xl",
    "mn 36 l 42",
    "1 pull torsade 59 et 3 pull 135 + livraison gratuite + cadeaux",
    "max 42/44",
    "3adili cmd taille42 eli binoir",
    "sabrine ishak 54 878 334 bizerte m.jemil",
    "ok 3adit 3l site",
    "slm,  cmandit deux  pantalons,  taille  l, ba3thtouli gris taille  s7i7,  w noir taille  akber, w zid mafich tiké  lifeha taille ?",
    "12as pas dispo"
]

for msg in messages:
    print(f"Original: {msg} -> Cleaned: {normalize_tunisian(msg)}")


# ==========================================
# 2. VOCABULARY
# ==========================================
vocab_arabizi = {
    "actions": ["dispo", "mawjoud", "mch mawjoud", "fama", "famma", "reste", "mazel", "thama", "fammech", "mafammech", "disponible", "3andek","3andkom"],
    "products": ["taille m", "pointure 42", "2xl", "5xl", "couleur rouge", "noir", "3andkom menou", "le modele"],
    "politeness": ["svp", "brabi", "aman", "3aychek", "yar7em weldik", "yfadhlek", "ykhalik", "mrc", "blh", "bellehi"]
}

vocab_arabe = {
    "actions": ["موجود", "فمة", "مازال", "عندكم", "متوفر", "بقي", "فمة منو"],
    "products": ["منو", "في الأكحل", "تاي 40", "طاي 36", "في الستوك", "لون أزرق", "كعبة"],
    "politeness": ["بربي", "عيشك", "من فضلك", "يرحم والديك","شكرًا", "لو تسمح"]
}

vocab_fr = {
    "actions": ["Est-ce disponible", "Dispo", "Y a-t-il du stock", "Vous avez", "Reste-t-il"],
    "products": ["en rouge", "en taille L", "ce modèle", "en magasin"],
    "politeness": ["svp", "stp", "merci", "s'il vous plait", ""]
}

vocab_eng = {
    "actions": ["Is it available", "Available", "In stock", "Do you have"],
    "products": ["in red", "size M", "this item", "this model"],
    "politeness": ["pls", "please", "thx", "thanks"]
}


# ==========================================
# 3. GENERATION ENGINE
# ==========================================
def generate_sentence_unique(intent, target_count):
    dataset = []
    seen_texts = set()
    attempts = 0
    max_attempts = target_count * 20

    print(f"🚀 Generating {target_count} phrases for {intent} with Arabizi logic...")

    while len(dataset) < target_count and attempts < max_attempts:
        attempts += 1

        # Style distribution (40% Arabizi, 30% Arabic, 20% FR, 10% ENG)
        style = random.choices(["arabizi", "arabe", "fr", "eng"], weights=[40, 30, 20, 10], k=1)[0]
        v = {"arabizi": vocab_arabizi, "arabe": vocab_arabe, "fr": vocab_fr, "eng": vocab_eng}[style]

        p = random.choice(v["products"])
        a = random.choice(v["actions"])
        poli = random.choice(v["politeness"])

        # Create structural variety
        struct_idx = random.randint(1, 3)
        if struct_idx == 1:
            raw = f"{a} {p} {poli}"
        elif struct_idx == 2:
            raw = f"{poli} {a} {p}"
        else:
            raw = f"{p} {a} {poli}"

        # Normalize (Handle 7, 3, 5 and Stretching)
        clean_text = normalize_tunisian(raw)

        if clean_text and clean_text not in seen_texts:
            seen_texts.add(clean_text)
            dataset.append({"text": clean_text, "label": intent})

    return dataset


if __name__ == "__main__":
    intent = "ASK_AVAILABILITY"
    data = generate_sentence_unique(intent, 1000)

    os.makedirs("data/manual", exist_ok=True)
    with open(f"data/manual/{intent}_unique.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

    print(f" Success Exported {len(data)} unique samples.")