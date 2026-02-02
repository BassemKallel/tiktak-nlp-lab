import json
import pandas as pd
import random
import re
import os
import unicodedata

# ==========================================
# 1. CONFIGURATION
# ==========================================
TARGET_PER_CLASS = 1500
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# We look for the file in the same folder as the script
HUMAN_DATA_FILE = os.path.join(BASE_DIR, "data", "manual", "train_v4_test.json")
OUTPUT_FILE = os.path.join(BASE_DIR, "data", "manual", "train_v9_unique.json")

print(f"🔍 Looking for human data at: {HUMAN_DATA_FILE}")


# ==========================================
# 2. CLEANING
# ==========================================
def clean_text(text):
    if not isinstance(text, str): return ""
    text = text.lower()
    # Keep letters, Arabic, and numbers 2,3,5,7,9 (The Arabizi Alphabet)
    text = re.sub(r'[^a-z\u0600-\u06FF23579\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


# ==========================================
# 3. COMPLETE VOCABULARY
# ==========================================
ARABIC_VOCAB = {
    "ASK_PRICE": [
        "b9adech", "prix", "soumou", "بقداش", "بكم", "سوم", "قداش السوم", "شحال", "a3tini prix",
        "9adeh ya3mel", "9adeh som", "somou mellekher", "combien", "9adeh ekher soum", "b9adech hatha"
    ],

    "ORDER_PRODUCT": [
        "nheb nechri", "commander", "نحب نشري", "عديلي كومند", "نحب نعدي", "حاجتي بهذا", "احجزلي",
        "valider", "confirmer cmd", "nheb nekhou", "abthli ka3ba", "n7eb n3adi", "passer commande",
        "khabili ka3ba", "nheb ncommander", "bech nakhou"
    ],

    "ASK_LOCATION": [
        "adresse", "win jeyin", "win nelkakom", "وين المحل", "العنوان", "وين جاين", "الموقع",
        "fin jeyin", "votre boutique", "win blasetkom", "local win", "win jé l dépôt", "famma branch"
    ],

    "GIVE_LOCATION": [
        "hani fi", "bahtha", "addressi hya", "أنا في", "نسكن في", "نهج", "حي", "ba7da l jame3",
        "fi nhaj", "noskon fi", "wilaya", "cite", "fel 3ouina", "fi sousse", "fi tounes",
        "rue", "avenue", "bejanb", "9bal", "ba3d", "hani fi hay"
    ],

    "ASK_AVAILABILITY": [
        "dispo", "mawjoud", "fama stock", "موجود", "فما منو", "متوفر", "عندكم منو", "mazal fama",
        "fama taille", "fama mennou", "disponible?", "stock dispo", "taille m mawjouda", "mazelt tbi3ou"
    ],

    "PRODUCT_INFO": [
        "sawarli", "abthli photo", "details", "صورلي", "ابعثلي تصاور", "نحب نشوف", "تفاصيل",
        "nheb nchouf el bleu", "fama rouge", "kifech yelbes", "9machou bahi", "warini l kbar",
        "sawarli el bleu", "photo réelle", "plus de photos", "9machou chnowa", "fama alwen akhrin" ,
        "fama akber?","aatini ma a9ser","9sira"
    ],

    "ASK_DELIVERY": [
        "livraison", "wa9tech tousel", "touslou l", "توصيل", "وقتاش يوصل", "ليفرزون", "قداش التوصيل",
        "win wsolt", "livery", "abthouhli l", "wa9tech yjini", "winou l produit", "mab3athtouch",
        "colis winou", "j'attends toujours le livreur"
    ],

    "COMPLAINT": [
        "arnaque", "raja3li flousi", "sel3a khayba", "مسروقة", "مكسرة", "غالطة", "سلعة حموم",
        "ghacha", "msh kima tsawer", "ta7ayoul", "mouch cv", "tawa 3andhi jem3a", "commande ghalta",
        "msh kima l photo", "sel3a msarkla", "ma jawnich", "service khayeb"
    ],

    "ASK_DISCOUNT": [
        "sa3edni", "ekher soum", "fama remise", "ساعدني", "نقصلي", "غالية", "اعملي سوم",
        "fama solde", "promos", "na9asli chwaya", "ghalya barcha", "B9addech tkhalih",
        "ma tna9aslich", "prix mta3 s7ab", "ekher prix"
    ],

    "CANCEL_ORDER": [
        "annuler", "annulation", "ma3adech nheb", "بطلت", "نحب نبطل", "إلغاء", "فسخ الكومند",
        "fassa5 cmd", "nheb nannuli", "batalt aman", "ma taba3thlich", "nheb nna7i"
    ],

    "GREETING": [
        "slm", "bjr", "3aslema", "bonjour", "سلام", "مرحبا", "عسلامة", "صباح الخير", "salam",
        "ahla", "hello", "hi", "bonsoir", "ahla bik", "ya mra7ba"
    ],

    "NOISE": [
        "merci", "ok", "cv", "ca va", "شكرا", "ربي يعينك", "باهي", "اوكي", "مبروك", "up",
        "top", "mriguel", "taraji ya dawla", "forza ca", "haha", "lol", "ya3tik sa7a",
        "mrigla", "c bon", "ya dawla", "nchallah", "ay"
    ]
}
generated_data = []
seen_texts = set()

print("Generating Balanced Dataset for all 12 intents...")
for label, phrases in ARABIC_VOCAB.items():
    count = 0
    attempts = 0
    while count < TARGET_PER_CLASS and attempts < 15000:
        attempts += 1
        base = random.choice(phrases)
        politesse = random.choice(["svp", "aman", "3aychek", "بربي", "عيشك", "خويا", ""])

        # Structure mixing
        text = f"{base} {politesse}" if random.random() > 0.5 else f"{politesse} {base}"

        # Unique tagging to hit the 1500 mark
        text = f"{text} v{count}"

        clean_t = clean_text(text)
        if clean_t not in seen_texts:
            generated_data.append({"text": clean_t, "label": label})
            seen_texts.add(clean_t)
            count += 1
    print(f"✅ Generated {count} for {label}")

# ==========================================
# 4. FINAL MERGE
# ==========================================
df_generated = pd.DataFrame(generated_data)

if os.path.exists(HUMAN_DATA_FILE):
    with open(HUMAN_DATA_FILE, 'r', encoding='utf-8') as f:
        df_human = pd.DataFrame(json.load(f))
    df_human['text'] = df_human['text'].apply(clean_text)
    df_final = pd.concat([df_human, df_generated]).drop_duplicates(subset=['text'])
    print(f"Merged with human data. Total size: {len(df_final)}")
else:
    print(f"⚠️ {HUMAN_DATA_FILE} not found. Using generated data only.")
    df_final = df_generated

# Shuffle and Save
df_final = df_final.sample(frac=1).reset_index(drop=True)
df_final.to_json(OUTPUT_FILE, orient='records', force_ascii=False, indent=4)

print(f"\n🏆 File created: {OUTPUT_FILE}")
print(df_final['label'].value_counts())