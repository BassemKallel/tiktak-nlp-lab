import random
import json
import os

# ==========================================
# 1. CONFIGURATION DU VOCABULAIRE PAR INTENT
# ==========================================

VOCAB_CONFIG = {

    # --- 1. DISPONIBILITÉ (ASK_AVAILABILITY) ---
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

    # --- 2. LIVRAISON (ASK_DELIVERY) ---
    "ASK_DELIVERY": {
        "arabizi": {
            "actions": ["wa9tech tousel", "fama livraison", "b9adeh livraison", "touslou", "chnowa frais",
                        "winou l colis", "tawsil"],
            "objects": ["l gabes", "l tounes", "l dar", "l commande", "fisa3", "l sousse", "3al blasa"],
            "politeness": ["svp", "brabi", "aman", "3aychek", ""]
        },
        "arabe": {
            "actions": ["وقتاش توصل", "فمة توصيل", "قداش التوصيل", "توصلو", "وين وصلت", "التوصيل مجاني", "سعر التوصيل"],
            "objects": ["لصفاقس", "للدار", "الكوموند", "لجنوب", "توة", "لبنزرت"],
            "politeness": ["بربي", "عيشك", "من فضلك", ""]
        },
        "fr": {
            "actions": ["Livraison à", "C'est quand la livraison", "Frais de port", "Vous livrez à",
                        "Temps de livraison", "Où est mon colis"],
            "objects": ["domicile", "Sousse", "Tunis", "combien", "gratuit", "rapidement"],
            "politeness": ["svp", "merci", "s'il vous plait", ""]
        },
        "eng": {
            "actions": ["Delivery to", "Shipping cost", "When will it arrive", "Do you deliver", "Shipping fee"],
            "objects": ["my home", "Tunisia", "fast", "free", "to Sfax"],
            "politeness": ["pls", "please", "thx", ""]
        }
    },

    # --- 3. COMMANDE (ORDER_PRODUCT) ---
    "ORDER_PRODUCT": {
        "arabizi": {
            "actions": ["n7eb ncommandi", "n3adi commande", "nechri", "nsob flous", "reservili", "countili", "jibha",
                        "nconfirmé"],
            "objects": ["ka3ba", "tawa", "hedhi", "l robe", "2 pièces", "panier", "wa7da", "l pc"],
            "politeness": ["svp", "brabi", "aman", "3aychek", ""]
        },
        "arabe": {
            "actions": ["نحب نشري", "نعدي كوموند", "احجزلي", "ابعثلي", "صبلي", "نشريها", "سجلي طلبية"],
            "objects": ["كعبة", "توة", "هذي", "زوز", "السلعة", "السروال", "منو"],
            "politeness": ["بربي", "عيشك", "يرحم والديك", ""]
        },
        "fr": {
            "actions": ["Je veux commander", "Passer commande", "J'achète", "Réserver", "Je prends", "Je valide"],
            "objects": ["ça", "maintenant", "deux articles", "ce produit", "le panier", "cette robe"],
            "politeness": ["svp", "merci", "s'il vous plait", ""]
        },
        "eng": {
            "actions": ["I want to order", "Buy now", "Place order", "Reserve for me", "I take it"],
            "objects": ["this", "one piece", "now", "it", "two items"],
            "politeness": ["pls", "please", "thx", ""]
        }
    },

    # --- 4. LOCALISATION (ASK_LOCATION) ---
    "ASK_LOCATION": {
        "arabizi": {
            "actions": ["winou", "win jé", "adresse", "win mawjoudin", "ab3athli localisation", "fama boutique"],
            "objects": ["l local", "l boutique", "fi tounes", "fi sfax", "l dépôt", "l magazin"],
            "politeness": ["svp", "brabi", "aman", ""]
        },
        "arabe": {
            "actions": ["وين المحل", "العنوان", "وين موجودين", "موقعكم", "اعطيني اللوكاليزاسيون", "فمة فرع"],
            "objects": ["في تونس", "بضبط", "المغازة", "المحل", "في سوسة"],
            "politeness": ["بربي", "عيشك", ""]
        },
        "fr": {
            "actions": ["Où êtes-vous", "Adresse du magasin", "Localisation", "C'est où", "Vous êtes situés où"],
            "objects": ["à Tunis", "exactement", "boutique", "le dépôt", "sur maps"],
            "politeness": ["svp", "merci", ""]
        },
        "eng": {
            "actions": ["Where are you", "Shop location", "Address please", "Send location", "Where is the store"],
            "objects": ["in Tunis", "exactly", "shop", "store"],
            "politeness": ["pls", "please", ""]
        }
    },

    # --- 5. PLAINTES (COMPLAINT) ---
    "COMPLAINT": {
        "arabizi": {
            "actions": ["majech", "retard barcha", "mekasser", "8alet", "mouch kima photo", "arnaque", "n7eb nraja3"],
            "objects": ["l colis", "l commande", "l produit", "sel3a", "flousi", "taille sghira"],
            "politeness": ["!!!", "??", "fffff", ""]
        },
        "arabe": {
            "actions": ["ماجاش", "تأخير برشا", "مكسر", "غالط", "غشة", "نحب نرجع", "سلعة خايبة"],
            "objects": ["الكولي", "الكوموند", "السلعة", "فلوسي", "القياس"],
            "politeness": ["!!!", "??", ""]
        },
        "fr": {
            "actions": ["Pas reçu", "En retard", "C'est cassé", "Erreur commande", "Arnaque", "Je veux rembourser"],
            "objects": ["mon colis", "le produit", "la commande", "argent", "qualité nulle"],
            "politeness": ["!!!", "???", "c'est grave", ""]
        },
        "eng": {
            "actions": ["Not received", "Very late", "Broken", "Wrong item", "Scam", "Refund please"],
            "objects": ["my order", "the package", "item", "money"],
            "politeness": ["!!!", "wtf", ""]
        }
    }
}

# Pour GREETING et NOISE, on fait des listes simples car la structure Action/Objet ne s'applique pas bien
SIMPLE_INTENTS = {
    "GREETING": [
        "slm", "bonjour", "3aslema", "hello", "hi", "coucou", "bjr", "salam", "ahla", "marhba",
        "bonsoir", "sbah l 5ir", "good morning", "salut", "cc", "hola"
    ],
    "NOISE": [
        "cv", "ca va", "chnowa ta3mel", "meteo", "tu es belle", "tu es bete", "hahaha", "lol",
        "ok", "merci", "d'accord", "bye", "nheb nekhdem", "partagé", "up", "prix", "adresse"
    ]
}


# ==========================================
# 2. MOTEUR DE GÉNÉRATION
# ==========================================

def generate_dataset_for_intent(intent_name, target_count):
    dataset = []
    seen_texts = set()
    attempts = 0
    max_attempts = target_count * 10

    print(f"⚙️ Génération de {target_count} phrases pour {intent_name}...")

    # CAS 1 : INTENTIONS SIMPLES (GREETING, NOISE)
    if intent_name in SIMPLE_INTENTS:
        base_words = SIMPLE_INTENTS[intent_name]
        # On boucle juste pour répéter ou combiner légèrement
        while len(dataset) < target_count and attempts < max_attempts:
            attempts += 1
            word = random.choice(base_words)
            # Parfois on ajoute de la ponctuation ou on double le mot pour varier
            variation = random.choice([word, word + " ?", word + " !", word + " " + word])

            if variation not in seen_texts:
                seen_texts.add(variation)
                dataset.append({"text": variation, "label": intent_name})
        return dataset

    # CAS 2 : INTENTIONS COMPLEXES (Action + Objet + Politesse)
    vocab = VOCAB_CONFIG.get(intent_name)
    if not vocab:
        print(f"❌ Erreur : Pas de vocabulaire pour {intent_name}")
        return []

    while len(dataset) < target_count and attempts < max_attempts:
        attempts += 1

        # Choix de la langue
        lang = random.choices(["arabizi", "arabe", "fr", "eng"], weights=[40, 30, 20, 10], k=1)[0]
        v_lang = vocab[lang]

        act = random.choice(v_lang["actions"])
        obj = random.choice(v_lang["objects"])
        pol = random.choice(v_lang["politeness"])

        # Variation de structure
        struct = random.random()
        text = ""

        if struct < 0.4:
            text = f"{act} {obj} {pol}"
        elif struct < 0.7:
            text = f"{pol} {act} {obj}"
        else:
            text = f"{obj} {act} {pol}"  # Ex: "l colis wa9tech yousel ?"

        # Nettoyage
        text = " ".join(text.split()).strip()

        # Ajout si unique
        if text not in seen_texts:
            seen_texts.add(text)
            dataset.append({"text": text, "label": intent_name})

    return dataset


# ==========================================
# 3. EXÉCUTION ET SAUVEGARDE
# ==========================================

# Créer le dossier s'il n'existe pas
output_dir = "data/manual"
os.makedirs(output_dir, exist_ok=True)

all_data = []

# Liste des intents à générer (Tu peux ajuster les nombres)
targets = {
    "ASK_AVAILABILITY": 1000,
    "ASK_DELIVERY": 1000,
    "ORDER_PRODUCT": 1000,
    "ASK_LOCATION": 1000,
    "COMPLAINT": 300,
    "GREETING": 100,
    "NOISE": 100
    # Note: ASK_PRICE a déjà été fait, mais tu peux l'ajouter ici si tu veux tout refaire
}

for intent, count in targets.items():
    data = generate_dataset_for_intent(intent, count)
    all_data.extend(data)
    print(f"✅ {len(data)} phrases générées pour {intent}")

# Sauvegarde d'un seul gros fichier fusionné
final_path = f"{output_dir}/train_augmented.json"
with open(final_path, "w", encoding="utf-8") as f:
    json.dump(all_data, f, ensure_ascii=False, indent=4)

print(f"\n🎉 TERMINÉ ! Fichier généré : {final_path}")
print(f"📊 Total : {len(all_data)} phrases prêtes pour l'entraînement.")