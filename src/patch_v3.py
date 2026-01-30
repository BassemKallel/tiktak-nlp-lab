import json
import random
import re

INPUT_FILE = "data/manual/train_v2_patched.json"
OUTPUT_FILE = "data/manual/train_v3_ultimate.json"


# ==========================================
# 2. THE NORMALIZER (MUST MATCH YOUR OTHER FILES)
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

    # Arabizi logic
    text = re.sub(r'(?<=[a-z])7|7(?=[a-z])', 'h', text)
    text = re.sub(r'(?<=[a-z])3|3(?=[a-z])', 'e', text)
    text = re.sub(r'(?<=[a-z])5|5(?=[a-z])', 'kh', text)
    text = re.sub(r'(?<=[a-z])9|9(?=[a-z])', 'q', text)
    text = re.sub(r'(?<=[a-z])2|2(?=[a-z])', 'dh', text)

    # Restore
    for i, s in enumerate(sizes): text = text.replace(f"__SIZE_{i}__", s)
    for i, m in enumerate(maths): text = text.replace(f"__MATH_{i}__", m)
    for i, p in enumerate(phones): text = text.replace(f"__PHONE_{i}__", p)

    # Phonetics & Cleaning
    text = text.replace("ch", "sh")
    text = re.sub(r"[إأآا]", "ا", text)
    text = re.sub(r"ة", "ه", text)
    text = re.sub(r"(.)\1{2,}", r"\1", text)
    text = re.sub(r"[^\w\s\u0600-\u06FF\+]", " ", text)
    return " ".join(text.split()).strip()


# ==========================================
# 3. PATCHING ENGINE
# ==========================================

try:
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        dataset = json.load(f)
    print(f"📂 Dataset V2 chargé : {len(dataset)} phrases.")
except FileNotFoundError:
    print(f"⚠️ Erreur : Je ne trouve pas {INPUT_FILE}.")
    dataset = []

new_data = []

# --- A. COMPLAINTS ---
scam_phrases = [
    "raja3li flousi", "rend moi mon argent", "yezzi bla tmanik",
    "sra9touni fi flousi", "voleur raja3 l flous", "c'est de l'arnaque",
    "ma 3adech n7eb, raja3li l'avance", "ghalta l commande, raja3li soumha",
    "winek ya arnaqueur", "tmanik feragh", "sraktouni","refund my money","give me back my money",
    "رجعلي فلوسي","يا سارق","رجع الفلوس","مدلي فلوس","ابعثلي فلوس"
]

# --- B. POSITIVE ORDERS ---
order_phrases = [
    "flousi 7adhra jibouli l commande", "jibha tawa flousk 7adhra",
    "waselli l dar w na3tik flousk", "n7ebha tawsal lyoum n5allask sur place"
]

# --- C. NOISE ---
noise_phrases = [
    "taraji ya dawla", "visca barca", "enti 3abd wala robot ?", "chnowa esmek"
]



def process_and_add(phrases, label, repeats):
    for text in phrases:
        clean_text = normalize_tunisian_v2(text)
        for _ in range(repeats):
            new_data.append({"text": clean_text, "label": label})


process_and_add(scam_phrases, "COMPLAINT", 4)
process_and_add(order_phrases, "ORDER_PRODUCT", 5)
process_and_add(noise_phrases, "NOISE", 5)

# --- D. SAVE ---
dataset.extend(new_data)
random.shuffle(dataset)

with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
    json.dump(dataset, f, ensure_ascii=False, indent=4)

print(f"💉 Injection terminée avec Normalisation !")
print(f"✅ FICHIER V3 CRÉÉ : {OUTPUT_FILE}")
print(f"📊 Total phrases : {len(dataset)}")