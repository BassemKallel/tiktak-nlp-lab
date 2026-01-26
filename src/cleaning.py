import random
import json

from IPython.core.display_functions import display


# --- ARABIZI ---
vocab_arabizi = {
    "actions": ["dispo", "mawjoud", "fama", "reste", "mazel", "thama", "fammech"],
    "products": ["taille M", "pointure 42", "couleur rouge", "noir", "stock", "en blanc", "3andkom menou", "le modele"],
    "politeness": ["svp", "brabi", "aman", "3aychek", ""]
}
# --- ARABE ---
vocab_arabe = {
    "actions": ["موجود", "فمة", "مازال", "عندكم", "متوفر", "بقي"],
    "products": ["منو", "في الأكحل", "تاي 40", "في الستوك", "لون أزرق", "كعبة"],
    "politeness": ["بربي", "عيشك", "من فضلك", ""]
}
# --- FRANÇAIS ---
vocab_fr = {
    "actions": ["Est-ce disponible", "Dispo", "Y a-t-il du stock", "Vous avez", "Reste-t-il"],
    "products": ["en rouge", "en taille L", "ce modèle", "en magasin", "immédiatement"],
    "politeness": ["svp", "merci", "s'il vous plait", ""]
}
# --- ANGLAIS ---
vocab_eng = {
    "actions": ["Is it available", "Available", "In stock", "Do you have"],
    "products": ["in red", "size M", "this item", "right now"],
    "politeness": ["pls", "please", ""]
}

# 👉 Lancer : generate_sentence_unique("ASK_AVAILABILITY", 1000)
dataset = []
seen_texts = set()  # 🔥 L'ASTUCE EST ICI : Un Set pour stocker les phrases uniques


# --- 2. FONCTIONS DE GÉNÉRATION ---

def generate_sentence_unique(intent, target_count):
    attempts = 0
    max_attempts = target_count * 5  # Sécurité pour éviter la boucle infinie

    while len(dataset) < target_count and attempts < max_attempts:
        attempts += 1

        # On tire au sort le style de langue
        style = random.choices(["arabizi", "arabe", "fr", "eng"], weights=[40, 30, 20, 10], k=1)[0]
        text = ""

        if style == "arabizi":
            p = random.choice(vocab_arabizi["products"])
            a = random.choice(vocab_arabizi["price_actions"])
            poli = random.choice(vocab_arabizi["politeness"])

            # Plus de variation de structure pour éviter les doublons
            rand_struct = random.random()
            if rand_struct < 0.33:
                text = f"{a} {p} {poli}"
            elif rand_struct < 0.66:
                text = f"{poli} {p} {a} ?"
            else:
                text = f"{p} {a} {poli} ?"

        elif style == "arabe":
            p = random.choice(vocab_arabe["products"])
            poli = random.choice(vocab_arabe["politeness"])
            text = f"{p} {poli}"

        elif style == "fr":
            p = random.choice(vocab_fr["products"])
            poli = random.choice(vocab_fr["politeness"])
            text = f"{p} {poli}"

        elif style == "eng":
            p = random.choice(vocab_eng["products"])
            poli = random.choice(vocab_eng["politeness"])
            text = f"{p} {poli}"

        # Nettoyage
        text = " ".join(text.split()).strip()

        # 🔥 VÉRIFICATION D'UNICITÉ 🔥
        if text not in seen_texts:
            seen_texts.add(text)  # On l'ajoute à la mémoire
            dataset.append({"text": text, "label": intent})  # On l'ajoute au dataset final

    if attempts >= max_attempts:
        print(
            f"⚠️ Attention : Seulement {len(dataset)} phrases uniques générées. Le vocabulaire est trop petit pour en faire {target_count}.")


# --- 3. EXÉCUTION ---
# Générer 1000 phrases UNIQUES pour le PRIX
generate_sentence_unique("ASK_AVAILABILITY", 1000)
intention = "ASK_AVAILABILITY"
# Sauvegarde
with open(f"{intentions}_unique.json", "w", encoding="utf-8") as f:
    json.dump(dataset, f, ensure_ascii=False, indent=4)

print(f"✅ {len(dataset)} phrases UNIQUES générées avec succès !")
display(dataset)  # Afficher les 10 premières