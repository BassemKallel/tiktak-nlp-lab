import pandas as pd
import random
import itertools
import os
import re


# ==========================================
# 1. OUTILS DE TRAITEMENT (DATA AUGMENTATION)
# ==========================================
def arabizi_to_latin(text):
    """
    Transforme les chiffres Arabizi en lettres pour augmenter le dataset.
    Ex: "n3adi" -> "naadi", "wa9tech" -> "waktech"
    """
    replacements = {'3': 'a', '5': 'kh', '7': 'h', '9': 'k', '8': 'gh', '2': 'a', '4': 'dh'}
    normalized = text
    for digit, letter in replacements.items():
        normalized = normalized.replace(digit, letter)
    return normalized


# ==========================================
# 2. COMPOSANTS DE PHRASES
# ==========================================

# Compléments d'objet (ce qu'on achète/veut)
COMPLEMENTS = {
    "LATIN": [
        "l commande", "l article", "l produit", "ka3ba", "l pack", "hedha", "sel3a",
        "la commande", "ce produit", "cet article", "le colis", "ça",
        "this product", "the order", "my purchase", "2 pièces", "cmd", "cmnd", "cette robe"
    ],
    "ARABIC": [
        "الكوموند", "المنتوج", "القطعة", "البضاعة", "هذا", "الباك", "السلعة",
        "الطلب", "قضيتي", "حقي", "كعبتين", "الطلبية"
    ]
}

# Formules de politesse (pour le réalisme)
POLITENESS = {
    "LATIN": ["", "svp", "brabi", "aman", "3aychek", "please", "s'il vous plait", "merci", "thx", "yar7am waldik",
              "bleh", "plz", "sahbi"],
    "ARABIC": ["", "يرحم والديك", "عيشك", "بربي", "أمان", "شكرا", "بالله", "يعيشك", "يا خويا"]
}

# Introductions (Salutations)
INTROS = {
    "LATIN": ["", "salem", "bonjour", "hi", "slt", "bjr", "3aslema", "brabi", "salam", "cc", "coucou", "slm", "aslema"],
    "ARABIC": ["", "السلام", "سلام", "أهلا", "عسلامة", "بربي", "صباح الخير"]
}

# ==========================================
# 3. LE CERVEAU (VOCABULAIRE ROBUSTE V2)
# ==========================================
VOCAB = {
    "ASK_PRICE": {
        "LATIN": {
            "core": [
                # Standard
                "b 9adeh", "9adech soum", "c'est à combien", "prix", "soumha",
                "chnowa soum", "c'est combien", "how much", "price please", "cost",
                # "Sale" / Abrégé
                "b9adeh", "b 9ade", "b9adé", "prix stp", "c cb", "9adeh", "soum", "prx"
            ],
            "comp": ["tawa", "livraison incluse ?", "le tout", "melle5er", "with shipping", "total", "mel le5er",
                     "sans livraison"]
        },
        "ARABIC": {
            "core": ["بقداش", "قداش السوم", "السوم", "على قداش", "البري قداش", "كم السعر", "بكم", "السعر"],
            "comp": ["توة", "بالتوصيل ؟", "الكل", "من لخر", "مع التوصيل"]
        }
    },

    "ASK_DISCOUNT": {
        "LATIN": {
            "core": [
                # Standard
                "sa3edni", "a3melli soum", "na9esli", "taya7li", "fama remise",
                "une remise", "un rabais", "c'est trop cher", "lower the price",
                # "Sale" / Émotionnel / Implicite
                "ghalya barcha", "soumha nar", "barcha flous", "sa3dni", "rmise",
                "zid sa3edni", "trop cher", "ghalya", "n9osli", "yesser ghalya"
            ],
            "comp": ["fiha", "fel soum", "chwaya", "fi l commande", "rani client", "bech nechri barcha",
                     "loyal customer", "zaweli"]
        },
        "ARABIC": {
            "core": ["ساعدني", "نقصلي", "فما رميز", "طيحلي", "غالية برشا", "اعملي سوم", "فمش بروموسيون", "سومها طالع",
                     "غالية", "نار", "برشا"],
            "comp": ["في السوم", "شوية", "راني كليون", "في الكومند", "باش نشري برشا", "عاللاخر"]
        }
    },

    "ORDER_PRODUCT": {
        "LATIN": {
            "core": [
                # 1. Français / Arabizi Correct
                "n3adi commande", "n7eb nechri", "je prends", "nconfirmé",
                "jibouli", "reservation", "livrili", "khalliheli",
                "nsob flous", "flousi 7adhra", "je commande", "i want to order",
                "buy this", "passer commande",

                # 2. Le "Vrai" Tunisien (SMS / Typos / Abréviations) - CRITIQUE POUR V2
                "nhb nchri", "n7b nechri", "bch n3adi", "nadi", "naadi", "n3di",
                "nheb cmd", "n7eb cmd", "n3adi cmd", "cmd", "je veux cmd",
                "cmnd", "comande", "comnd", "cmande", "cmnt", "command",
                "bch ne5ou", "nheb nekhou", "nhb nekhou", "reserver", "versilkom"
            ],
            "comp": ["tawa", "2 pièces", "sur place", "par poste", "à domicile", "via post", "now",
                     "mon argent est prêt", "suite", "vite"]
        },
        "ARABIC": {
            "core": ["نعدي كومند", "نحب نشري", "جيبولي", "نخلصك", "احجزلي", "خبيها", "نشري", "فلوسي حاضرة", "صبيتلكم",
                     "باش نعدي", "نعدي طلبية", "صبلي"],
            "comp": ["توة", "كعبتين", "بالبوسطة", "عالحساب", "للدار", "توا"]
        }
    },

    "CANCEL_ORDER": {
        "LATIN": {
            "core": ["batalet", "annuli", "n7eb nalghi", "ma3adech n7eb", "fasakh", "supprime", "ne l'envoie pas",
                     "sayé chrit", "j'annule", "annuler la commande", "je ne veux plus", "cancel order",
                     "delete my order"],
            "comp": ["l order", "kol chay", "mon achat", "la demande", "c'est bon", "dsl", "tout de suite", "désolé",
                     "finalement non", "right now", "stop"]
        },
        "ARABIC": {
            "core": ["بطلت", "فسخ", "نحب نلغي", "معادش نحب", "انولي", "وقف", "ما تبعثش", "إلغاء", "بطلنا"],
            "comp": ["الكومند", "الطلب", "كل شي", "شريت صايي", "سامحني", "الطلبية", "توة"]
        }
    },

    "ASK_LOCATION": {
        "LATIN": {
            "core": [
                # Standard
                "win", "winjeyin", "l adresse", "localisation", "boutique",
                "emplacement", "blasa", "winkom", "win tosknou", "c'est où",
                "votre adresse", "où êtes vous", "le magasin", "where", "location",
                # "Sale"
                "adr", "addresse", "local", "gps", "win jaia", "site", "place"
            ],
            "comp": ["beldhabet", "fi tounes ?", "exactement", "mta3kom", "fi sousse ?", "gps", "centre ville",
                     "à tunis", "votre local", "sur maps", "adresse exacte", "city"]
        },
        "ARABIC": {
            "core": ["وين", "العنوان", "لوكاليزاسيون", "وين جايين", "المحل", "البلاصة", "وينكم", "موقعكم", "بلاصة"],
            "comp": ["بالظبط", "متاعكم", "وين تسكنو", "في تونس", "المقر", "في سوسة"]
        }
    },

    "ASK_AVAILABILITY": {
        "LATIN": {
            "core": ["dispo", "mawjoud", "fama", "mazel", "stock", "thama", "reste", "en stock", "3andkom", "fammech",
                     "disponible", "il en reste", "vous avez", "available", "do you have", "is there", "any left",
                     "out of stock"],
            "comp": ["menou ?", "taille", "couleur", "kima photo", "ce modèle", "maintenant", "en magasin", "right now",
                     "in store"]
        },
        "ARABIC": {
            "core": ["موجود", "فما", "مازال", "عندكم", "فمة", "متوفر", "فمش", "في الستوك", "بقي"],
            "comp": ["منو", "قياس", "لون", "كيما الفوطو"]
        }
    },

    "ASK_DELIVERY": {
        "LATIN": {
            "core": [
                # Standard
                "wa9tech tousel", "fama livraison", "b9adeh livraison", "touslou",
                "chnowa frais", "winou l colis", "tawsil", "livraison à",
                "c'est quand la livraison", "frais de port", "vous livrez à",
                # Cas limites / Confusions fréquentes
                "winou l produit", "retard", "livraison", "wa9tech", "chniya livraison", "win weslet"
            ],
            "comp": ["l gabes", "l tounes", "l dar", "l commande", "fisa3", "l sousse", "3al blasa", "domicile",
                     "sousse", "tunis", "combien", "gratuit", "rapidement"]
        },
        "ARABIC": {
            "core": ["وقتاش توصل", "فمة توصيل", "قداش التوصيل", "توصلو", "وين وصلت", "التوصيل مجاني", "سعر التوصيل",
                     "وينو المنتوج"],
            "comp": ["لصفاقس", "للدار", "الكوموند", "لجنوب", "توة", "لبنزرت"]
        }
    },

    "COMPLAINT": {
        "LATIN": {
            # CORRECTION MAJEURE V2 : Distinction sémantique "Flous"
            "core": [
                "mkasra", "ghalta", "ma wesletch", "retard", "mouch kima", "t7ayel",
                "arnaque", "raja3li flousi", "catastrophe", "sra9touni", "winhom flousi",
                "cassé", "pas reçu", "rend l'argent", "scam", "refund", "flousi mchet 7ram",
                "klelouli 3argi", "degoutage", "ya sra9"
            ],
            "comp": ["l commande", "sel3a", "l photo", "barcha", "3alekher", "yezzi", "winou l livreur", "flousi",
                     "mon argent", "qualité nulle", "service client", "disappointed"]
        },
        "ARABIC": {
            "core": ["مكسرة", "غالطة", "روطار", "تحيل", "مش كيما", "رجعلي فلوسي", "سلعة خايبة", "غشة", "كارثة", "سرقة",
                     "ويني فلوسي", "فلوسي مشات حرام", "يا سارق"],
            "comp": ["السلعة", "برشا", "عللخر", "ياخي وينكم", "الكومند", "فلوسي", "توة", "الليفرور"]
        }
    }
}

# Phrases "poubelle" pour apprendre au modèle à ignorer le hors-sujet
NOISE_PHRASES = [
    "cv", "ca va", "tu es robot", "bot", "hhh", "lol", "mdr", "visca barca", "real madrid",
    "taraji", "club", "foot", "meteo", "chnowa ta3mel", "tu es beau", "mariage", "politique",
    "bonjour", "salem", "coucou", "hi", "bye", "bonne nuit", "ok", "d'accord", "merci",
    "bien", "non", "oui", "haha", "??", "!!!", "nheb norkod", "fama match", "t'es qui",
    "good morning", "how are you", "spam", "test", "123", "quoi", "pk", "mela s5ana",
    "antirobot", "chnowa rayek", "winek", "ça roule", "what's up", "chokran"
]


# ==========================================
# 4. GÉNÉRATEUR
# ==========================================
def generate_multilingual_dataset(target_per_class=1500):
    dataset = []
    print(f"🚀 Génération du Dataset V2 (Mode Robuste)...")

    for label, script_data in VOCAB.items():
        print(f"   - Traitement de {label}...")
        generated_unique = set()

        target_per_script_block = int(target_per_class / 2)

        for script_type, phrases in script_data.items():

            compatible_intros = INTROS[script_type]
            compatible_politeness = POLITENESS[script_type]
            compatible_objects = COMPLEMENTS[script_type]

            # Fusion des compléments spécifiques et génériques
            all_complements = phrases["comp"] + compatible_objects

            # Création des combinaisons (Cartesian Product)
            combinations = list(itertools.product(
                compatible_intros, phrases["core"], all_complements, compatible_politeness
            ))
            random.shuffle(combinations)

            count = 0
            for intro, core, comp, pol in combinations:
                if count >= target_per_script_block:
                    break

                parts = [intro, core, comp, pol]
                text = " ".join([p for p in parts if p.strip()])
                text = " ".join(text.split())

                if text not in generated_unique:
                    dataset.append({"text": text, "label": label})
                    generated_unique.add(text)
                    count += 1

                # Data Augmentation (Transformation Arabizi -> Latin)
                # Utile pour apprendre "n3adi" ET "naadi"
                if script_type == "LATIN" and any(c.isdigit() for c in text):
                    text_latin = arabizi_to_latin(text)
                    if text_latin != text and text_latin not in generated_unique:
                        dataset.append({"text": text_latin, "label": label})
                        generated_unique.add(text_latin)

    # Ajout du NOISE (Bruit)
    print(f"   - Génération du NOISE...")
    for _ in range(int(target_per_class)):
        text = random.choice(NOISE_PHRASES)
        dataset.append({"text": text, "label": "NOISE"})

    df = pd.DataFrame(dataset)
    # Mélange final
    df = df.sample(frac=1).reset_index(drop=True)
    return df


# ==========================================
# 5. EXÉCUTION
# ==========================================
if __name__ == "__main__":
    # Génération
    df_final = generate_multilingual_dataset(target_per_class=1500)

    # Chemin de sauvegarde
    output_path = os.path.join("..\..\data", "manual", "train_v3_multilingual.json")
    if not os.path.exists(os.path.dirname(output_path)):
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

    df_final.to_json(output_path, orient="records", force_ascii=False, indent=4)

    print("\n" + "=" * 50)
    print(f" DATASET V2 GÉNÉRÉ AVEC SUCCÈS !")
    print(f" Fichier : {output_path}")
    print(f" Total : {len(df_final)} phrases")
    print("=" * 50)