import json
import pandas as pd
import random
import re
import unicodedata

# ==========================================
# 1. CONFIGURATION
# ==========================================
TARGET_PER_CLASS = 3500  # Objectif MAX (on s'arrêtera avant si pas assez de données uniques)
OUTPUT_FILE = "train_v8_unique.json"
FILES_TO_LOAD = {
    "V4": "train_v4_final.json",  # Données humaines
    "V7": "train_v7_normalized.json"  # Données synthétiques
}

print("🚀 Démarrage de la fusion V8 (Strictement Unique)...")


# ==========================================
# 2. OUTILS
# ==========================================
def clean_text(text):
    """Nettoyage léger préversant l'Arabe."""
    if not isinstance(text, str): return str(text)
    text = unicodedata.normalize('NFKC', text)
    text = text.lower()
    # On garde lettres, chiffres et espaces. On vire la ponctuation excessive.
    text = re.sub(r'[^\w\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def add_realistic_typos(text):
    """Simule des fautes sur 15% des phrases."""
    if len(text) < 5 or random.random() > 0.15:
        return text
    chars = list(text)
    idx = random.randint(0, len(chars) - 2)
    error_type = random.choice(['swap', 'drop', 'repeat'])
    if error_type == 'swap':
        chars[idx], chars[idx + 1] = chars[idx + 1], chars[idx]
    elif error_type == 'drop':
        chars.pop(idx)
    elif error_type == 'repeat':
        chars.insert(idx, chars[idx])
    return "".join(chars)


# ==========================================
# 3. GÉNÉRATEUR ARABE (Unique)
# ==========================================
ARABIC_VOCAB = {
    "ASK_PRICE": ["بقداش", "بكم", "سوم", "قداش السوم", "شحال", "اعطيني السوم", "السعر بربي", "بقداش هذا",
                  "غالي ولا رخيص"],
    "ORDER_PRODUCT": ["نحب نشري", "عديلي كومند", "صبلي", "نحب نعدي", "حاجتي بهذا", "احجزلي", "ابعثلي كعبة", "نخلص كاش"],
    "ASK_LOCATION": ["وين", "وين المحل", "العنوان", "وين جاين", "الموقع", "ابعتلي اللوكيشن", "فين البلاصة"],
    "ASK_AVAILABILITY": ["موجود", "فما منو", "مزالت كاينة", "متوفر", "فما تاي", "فما نوار", "عندكم منو"],
    "ASK_DELIVERY": ["توصيل", "وقتاش يوصل", "ليفرزون", "قداش التوصيل", "يوصل للجنوب", "وينو الليفرور", "المانة وصلت؟"],
    "COMPLAINT": ["مسروقة", "مكسرة", "غالطة", "سلعة حموم", "رجعلي فلوسي", "تحيل", "ما عجبتنيش", "وينهم فلوسي"],
    "ASK_DISCOUNT": ["ساعدني", "نقصلي", "غالية", "سوم غالي", "اعملي سوم", "فما صولد", "بروموسيون"],
    "CANCEL_ORDER": ["بطلت", "نحب نبطل", "إلغاء", "فسخ الكومند", "ما تبعثش", "سامحني بطلت"],
    "NOISE": ["سلام", "مرحبا", "عسلامة", "شكرا", "ربي يعينك", "باهي", "اوكي", "صحة", "مبروك"]
}

arabic_list = []
seen_arabic = set()  # Pour éviter les doublons dans la génération

print("👳 Génération Arabe (Unique)...")
for label, phrases in ARABIC_VOCAB.items():
    count = 0
    # On essaie de générer jusqu'à 600 phrases uniques par classe
    attempts = 0
    while count < 600 and attempts < 3000:
        attempts += 1
        base = random.choice(phrases)
        politesse = random.choice(["يرحم والديك", "عيشك", "بربي", "خويا", ""])

        if random.random() > 0.5:
            text = f"{base} {politesse}".strip()
        else:
            text = f"{politesse} {base}".strip()

        clean_t = clean_text(text)

        # Vérification unicité
        if clean_t not in seen_arabic:
            arabic_list.append({"text": clean_t, "label": label})
            seen_arabic.add(clean_t)
            count += 1

df_arabic = pd.DataFrame(arabic_list)
print(f"   -> {len(df_arabic)} phrases arabes uniques générées.")

# ==========================================
# 4. CHARGEMENT & DÉDOUBLONNAGE
# ==========================================

# A. Chargement V4 (Humain)
try:
    with open(FILES_TO_LOAD["V4"], 'r', encoding='utf-8') as f:
        df_v4 = pd.DataFrame(json.load(f))
    df_v4['text'] = df_v4['text'].apply(clean_text)
    # Dédoublonnage V4
    before = len(df_v4)
    df_v4 = df_v4.drop_duplicates(subset=['text'])
    print(f"📂 V4 chargé : {len(df_v4)} uniques (supprimé {before - len(df_v4)} doublons).")
except:
    df_v4 = pd.DataFrame(columns=['text', 'label'])
    print("⚠️ V4 non trouvé.")

# B. Chargement V7 (Synthétique)
try:
    with open(FILES_TO_LOAD["V7"], 'r', encoding='utf-8') as f:
        df_v7 = pd.DataFrame(json.load(f))
    # Dédoublonnage V7
    before = len(df_v7)
    df_v7 = df_v7.drop_duplicates(subset=['text'])
    print(f"📂 V7 chargé : {len(df_v7)} uniques (supprimé {before - len(df_v7)} doublons).")
except:
    raise Exception("Il faut le fichier V7 !")

# ==========================================
# 5. FUSION STRICTE (SANS DUPLICATION)
# ==========================================
final_frames = []
labels = df_v7['label'].unique()

print("⚗️ Fusion intelligente (Priorité: Humain > Arabe > Synthétique)...")

for label in labels:
    # 1. On prend tout le V4 unique
    sub_v4 = df_v4[df_v4['label'] == label]

    # 2. On prend tout l'Arabe unique
    sub_ara = df_arabic[df_arabic['label'] == label]

    # 3. On calcule ce qu'il reste à combler
    current_count = len(sub_v4) + len(sub_ara)
    missing = TARGET_PER_CLASS - current_count

    # 4. On prend le V7 (Synthétique)
    sub_v7 = df_v7[df_v7['label'] == label]

    # LOGIQUE ANTI-DOUBLON :
    # On ne prend QUE ce qui est disponible dans V7 jusqu'à la limite.
    # Si missing > len(sub_v7), on prend tout sub_v7 et on s'arrête (pas de clonage).
    take_n = min(missing, len(sub_v7))

    if take_n > 0:
        # On prend les 'take_n' premières phrases de V7
        fill_v7 = sub_v7.head(take_n).copy()

        # On ajoute les fautes de frappe UNIQUEMENT sur cette partie synthétique
        fill_v7['text'] = fill_v7['text'].apply(add_realistic_typos)

        combined = pd.concat([sub_v4, sub_ara, fill_v7])
    else:
        # On a déjà assez de données humaines/arabes
        combined = pd.concat([sub_v4, sub_ara])

    # Ultime sécurité : on redédoublonne le tout pour cette classe
    combined = combined.drop_duplicates(subset=['text'])

    final_frames.append(combined)
    print(f"   -> {label} : {len(combined)} phrases uniques.")

# ==========================================
# 6. EXPORT
# ==========================================
df_final = pd.concat(final_frames).sample(frac=1).reset_index(drop=True)

# Vérification finale
duplicates = df_final.duplicated(subset=['text']).sum()
if duplicates > 0:
    print(f"⚠️ Attention : {duplicates} doublons trouvés (suppression...)")
    df_final = df_final.drop_duplicates(subset=['text'])

df_final.to_json(OUTPUT_FILE, orient='records', force_ascii=False, indent=4)

print("=" * 50)
print(f"🏆 DATASET V8 UNIQUE GÉNÉRÉ : {OUTPUT_FILE}")
print(f"📊 Total : {len(df_final)} phrases.")
print(f"✨ Doublons : 0 (Garanti)")
print("=" * 50)