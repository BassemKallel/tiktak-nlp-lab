import json
import random

# 1. Charger le dataset V1
INPUT_FILE = "data/manual/train_augmented.json"
OUTPUT_FILE = "data/manual/train_v2_patched.json"

try:
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        dataset = json.load(f)
    print(f"📂 Dataset V1 chargé : {len(dataset)} phrases.")
except FileNotFoundError:
    print("⚠️ Fichier V1 introuvable. Assure-toi d'avoir 'train_augmented.json'.")
    dataset = []

# --- GÉNÉRATEUR DE PATCH ---
new_data = []

# A. NÉGOCIATION & PRIX (Le mot "t7seb", "ghali", "aide-moi")
# Cible : ASK_PRICE
vocab_nego = {
    "verbs": ["t7sebheli", "t5alliha", "t7sebha", "ta3melli", "t5alli"],
    "adjectives": ["melle5er", "b9adeh", "soum behi", "bléch flous", "bel gros"],
    "complaints": ["ghali barcha", "soumha tala3", "mouch ghali chwaya ?", "na9esli chwaya", "sa3edni"]
}

for _ in range(60):  # On génère 60 phrases de négo
    struct = random.choice([1, 2, 3])
    if struct == 1:
        text = f"b9adeh {random.choice(vocab_nego['verbs'])} {random.choice(vocab_nego['adjectives'])} ?"
    elif struct == 2:
        text = f"{random.choice(vocab_nego['complaints'])}, {random.choice(vocab_nego['verbs'])} ?"
    else:
        text = f"brabi {random.choice(vocab_nego['verbs'])} b soum behi"

    new_data.append({"text": text, "label": "ASK_PRICE"})

# B. PAIEMENT POSITIF (Combattre la paranoïa "Flous = Arnaque")
# Cible : ORDER_PRODUCT
vocab_pay = {
    "actions": ["nsob", "nversi", "n5allas", "payement", "nadfa3"],
    "money": ["l flous", "l montant", "l avance", "tawa", "par carte"],
    "context": ["win ?", "kifach ?", "3andkom RIB ?", "c'est bon", "9oli kifach"]
}

for _ in range(60):
    text = f"{random.choice(vocab_pay['actions'])} {random.choice(vocab_pay['money'])} {random.choice(vocab_pay['context'])}"
    new_data.append({"text": text, "label": "ORDER_PRODUCT"})

# C. ANNULATION (Nouvelle notion)
# Cible : ORDER_PRODUCT (Action sur la commande)
vocab_cancel = {
    "verbs": ["annule", "battalt", "ma 3adech n7eb", "fasakh", "cancel"],
    "obj": ["commande", "l achat", "li chritou", "tout", ""]
}

for _ in range(40):
    text = f"{random.choice(vocab_cancel['verbs'])} {random.choice(vocab_cancel['obj'])} svp"
    new_data.append({"text": text, "label": "ORDER_PRODUCT"})

# D. BRUIT / NOISE (Phrases pièges du quotidien)
# Cible : NOISE
noise_phrases = [
    "chnowa ftour lyoum", "winek cv", "tu es robot ?", "win toskon",
    "forza taraji", "visca barca", "3andi devoir", "n7eb norkod",
    "mela s5ana", "ma fhemtech", "lol mdr", "hahaha", "rabi m3ak",
    "bonjour ca va", "slm", "coucou", "hi", "t'es qui"
]
# On les duplique pour qu'ils pèsent lourd
for _ in range(3):
    for phrase in noise_phrases:
        new_data.append({"text": phrase, "label": "NOISE"})

# 3. Fusion et Sauvegarde
print(f"💉 Injection de {len(new_data)} nouvelles phrases correctives...")
dataset.extend(new_data)
random.shuffle(dataset)

with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
    json.dump(dataset, f, ensure_ascii=False, indent=4)

print(f"✅ PATCH V2 TERMINÉ ! Fichier : {OUTPUT_FILE}")
print(f"📊 Nouveau total : {len(dataset)} phrases.")