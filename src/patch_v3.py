import json
import random

# 1. On charge la V2 (pour garder les acquis)
INPUT_FILE = "data/manual/train_v2_patched.json"
OUTPUT_FILE = "data/manual/train_v3_ultimate.json"

try:
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        dataset = json.load(f)
    print(f"📂 Dataset V2 chargé : {len(dataset)} phrases.")
except FileNotFoundError:
    print("⚠️ Erreur : Je ne trouve pas 'train_v2_patched.json'.")
    dataset = []

new_data = []

# --- A. CORRECTION "FLOUS = ARNAQUE" (Ré-équilibrage) ---
# Le modèle doit comprendre : "Win nsob flous" = ORDER, mais "Raja3li flousi" = COMPLAINT
scam_phrases = [
    "raja3li flousi", "rend moi mon argent", "yezzi bla tmanik",
    "sra9touni fi flousi", "voleur raja3 l flous", "c'est de l'arnaque",
    "ma 3adech n7eb, raja3li l'avance", "ghalta l commande, raja3li soumha",
    "winek ya arnaqueur", "tmanik feragh"
]
for _ in range(4): # On les répète pour bien marquer le coup
    for text in scam_phrases:
        new_data.append({"text": text, "label": "COMPLAINT"})


# --- B. CORRECTION "COMMANDE PRIORITAIRE" ---
# Le modèle doit comprendre : "Jibouli (Livraison)" + "Flous 7adhra (Paiement)" = ORDER
order_phrases = [
    "flousi 7adhra jibouli l commande",
    "jibha tawa flousk 7adhra",
    "waselli l dar w na3tik flousk",
    "n7ebha tawsal lyoum n5allask sur place",
    "flousk testanna fik jibha",
    "commande confirmée jibouheli"
]
for _ in range(5):
    for text in order_phrases:
        new_data.append({"text": text, "label": "ORDER_PRODUCT"})


# --- C. CORRECTION DU BRUIT (Foot, Robot, Méta) ---
noise_phrases = [
    "mabrouk rbe7to lyoum", "taraji ya dawla", "visca barca", "aller le real",
    "enti 3abd wala robot ?", "chnowa rayek fel match", "tu es intelligent",
    "win toskon enti", "chnowa esmek", "antirobot", "spam", "bonjour", "cv"
]
for _ in range(5):
    for text in noise_phrases:
        new_data.append({"text": text, "label": "NOISE"})


# --- D. SAUVEGARDE V3 ---
dataset.extend(new_data)
random.shuffle(dataset)

with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
    json.dump(dataset, f, ensure_ascii=False, indent=4)

print(f"💉 Injection terminée !")
print(f"✅ FICHIER V3 CRÉÉ : {OUTPUT_FILE}")
print(f"📊 Total phrases : {len(dataset)}")