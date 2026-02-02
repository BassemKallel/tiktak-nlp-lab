import random
import json
import re

# --- 1. CONFIGURATION ---
SAMPLES_PER_INTENT = 2000  # Objectif : ~30 000 phrases au total
OUTPUT_FILE = "dataset_tunbert_final_v5.json"

# --- 2. DICTIONNAIRE DE SLANG (ABRÉVIATIONS RÉALISTES) ---
# C'est ici que l'IA apprend à comprendre le langage SMS tunisien.

slang_map = {
    # EXISTENCE
    "famma": ["fma", "fama", "faamma", "fmm"],
    "menou": ["mnou", "mennou", "mnw"],
    "mawjoud": ["mawjud", "mwjoud", "mwj"],
    "dispo": ["dsp", "disponible"],

    # COMMANDE / ACTION
    "commande": ["cmd", "cmnd", "cmmnde", "comonde", "comande"],
    "commander": ["ncommander", "ncmdi", "n3adi cmd"],
    "nechri": ["nchri", "nechry"],
    "n3adi": ["n3di", "na3mel"],
    "na5ou": ["nekhou", "nkhou", "ne5ou", "nakh"],

    # PRIX
    "b9adeh": ["b9adech", "b9dech", "b9dh", "9adeh", "9adech", "9desh", "9dsh", "9dh", "kadesh", "kadeh", "kdh",
               "kddh"],
    "soum": ["som", "prix"],
    "ghali": ["ghli", "ghaly"],
    "r5is": ["rkhis", "rxis"],

    # ANNULATION / NÉGATION
    "n7eb": ["nheb", "nhb", "n7b", "n7ib"],
    "nannuli": ["nanuli", "nannule", "nanule"],
    "nbatel": ["nbtl", "nbtel", "nbattel"],
    "annule": ["annul", "anule"],
    "ma3adech": ["ma3adch", "maadch", " معادش"],

    # POLITESSE & FILLERS
    "aman": ["amn", "plz", "aman"],
    "brabi": ["brbi", "bllhi", "bellehi"],
    "3aychek": ["aychk", "3ychk", "merci"],
    "khouya": ["5ouya", "khy", "frere", "sa7bi"],
    "salam": ["slm", "cc", "salem"],
    "bonjour": ["bjr", "bonjouuur", "bj"],
    "ca va": ["cv", "cava"],
    "livraison": ["livraison", "livrison", "livr"],
    "tawa": ["taw", "twa"],
    "wa9tech": ["w9tech", "wa9tich", "wakt"],
    "kifech": ["kifh", "kifch", "kifeh"]
}


# --- 3. FONCTIONS DE NETTOYAGE ET VARIATION ---

def inject_tunisian_slang(text):
    """
    Remplace les mots par leurs abréviations slang (Probabilité 60%).
    Ex: 'b9adeh soum commande' -> 'kdh som cmd'
    """
    words = text.split()
    new_words = []

    for word in words:
        lower_word = word.lower()
        # Si le mot a des variantes slang, on remplace aléatoirement
        if lower_word in slang_map and random.random() < 0.6:
            variation = random.choice(slang_map[lower_word])
            # On essaye de garder la casse originale (Majuscule/Minuscule)
            if word[0].isupper():
                variation = variation.capitalize()
            new_words.append(variation)
        else:
            new_words.append(word)

    return " ".join(new_words)


arabizi_nums = {"2": "a", "3": "a", "4": "dh", "5": "kh", "7": "h", "8": "gh", "9": "q"}


def normalize_arabizi_numbers(text):
    """Normalisation : n7eb -> nheb"""
    norm = text.lower()
    for digit, letter in arabizi_nums.items():
        norm = norm.replace(digit, letter)
    return norm


def clean_text(text):
    """
    Nettoyage PRUDENT :
    1. Réduit les lettres répétées > 2 fois (barchaaaa -> barchaa)
    2. Ne touche PAS aux chiffres collés (n7eb reste n7eb)
    """
    text = re.sub(r'(.)\1{2,}', r'\1\1', text)
    return re.sub(r'\s+', ' ', text).strip()


def apply_style_variation(text):
    """
    Variation de style SANS coller les mots.
    Juste Casse et Ponctuation.
    """
    # Variation Majuscule/Minuscule
    r = random.random()
    if r < 0.4:
        text = text.lower()
    elif r < 0.5:
        text = text.upper()

    # Ponctuation
    if random.random() < 0.2:
        text += random.choice([".", " !", " ?", " !!", "..."])

    return text


# --- 4. VOCABULAIRE ---

vocab = {
    "common": {
        "pol": ["svp", "stp", "brabi", "bellehi", "3aychek", "aman", "plz", "s'il vous plait", "y3aychek", "3afak",
                "merci d'avance"],
        "pers": ["khouya", "sahbi", "5ouya", "admin", "monsieur", "madame", "lekipe", "3zizi", "chef", "frère",
                 "sa7bi"],
        "time": ["tawa", "lyoum", "fisa3", "tout de suite", "maintenant", "now", "asap", "ghodwa", "lila", "urgent"]
    },
    "tn": {
        "p": ["survetement", "pull", "mrioul", "serwal", "jean", "kalsita", "sbabit", "blouson", "costume", "montre",
              "sac", "casquette", "parfum", "ensemble", "pyjama", "gilet", "tricot", "chemise", "capuche", "espadrille",
              "sebbat", "lunettes", "ceinture"],
        "c": ["ak7el", "abyadh", "a7mer", "azre9", "a5dher", "asfer", "gris", "bouni", "rose", "move", "k7ol", "bordo",
              "beji", "orange", "foncé", "clair"],
        "s": ["S", "M", "L", "XL", "XXL", "38", "39", "40", "41", "42", "43", "44", "oversize", "standard"],
        "adj": ["jdid", "original", "luxe", "behine", "meziane", "r5is", "ghali", "top", "hbel", "tendance", "sport"],
        "loc": ["Tunis", "Sfax", "Sousse", "Ariana", "Gabes", "Bizerte", "Nabeul", "Monastir", "Kairouan", "Gafsa",
                "Ben Arous", "Marsa"]
    },
    "ar": {
        "p": ["سروال", "مريول", "ساعة", "صباط", "قميص", "بدلة", "حقيبة", "كسوة", "جاكيت", "عطر", "قباعة", "حذاء",
              "فستان", "نظارات", "جينز"],
        "c": ["أكحل", "أبيض", "أحمر", "أزرق", "أخضر", "أصفر", "رمادي", "بني", "وردي", "كحلي", "أسود", "برتقالي"],
        "s": ["S", "M", "L", "XL", "XXL", "كبير", "صغير"],
        "adj": ["جديد", "أصلي", "فخم", "ممتاز", "رخيص", "غالي", "روعة", "موضة", "رياضي"],
        "loc": ["تونس", "صفاقس", "سوسة", "أريانة", "قابس", "بنزرت", "نابل", "القيروان", "قفصة"]
    },
    "fr": {
        "p": ["survêtement", "pull", "t-shirt", "pantalon", "jean", "chemise", "veste", "montre", "sac", "casquette",
              "baskets", "chaussures", "robe", "blouson", "costume", "sweat"],
        "c": ["noir", "blanc", "rouge", "bleu", "vert", "jaune", "gris", "marron", "rose", "beige", "violet", "marine"],
        "s": ["S", "M", "L", "XL", "XXL", "40", "42", "38", "44"],
        "adj": ["neuf", "original", "luxe", "sport", "slim", "fashion", "pas cher", "cher", "top", "tendance", "chic"],
        "loc": ["Tunis", "Sfax", "Sousse", "Ariana", "Bizerte", "Nabeul"]
    },
    "en": {
        "p": ["tracksuit", "hoodie", "t-shirt", "pants", "jeans", "shirt", "jacket", "watch", "bag", "cap", "sneakers",
              "shoes", "dress", "suit"],
        "c": ["black", "white", "red", "blue", "green", "yellow", "grey", "brown", "pink", "purple"],
        "s": ["S", "M", "L", "XL", "XXL"],
        "adj": ["new", "original", "luxury", "sporty", "slim", "fashion", "cheap", "expensive", "cool", "trendy"],
        "loc": ["Tunis", "Sfax", "Sousse"]
    }
}

# --- 5. TEMPLATES COMPLETS (15 CLASSES) ---

templates = {
    "ORDER_PRODUCT": {
        "arabizi": ["N7eb nechri {p} {pol}", "N7eb n3adi commande {p} {c}", "A3tini wa7da {p} {adj}",
                    "2ena n7eb na5ou {p} {s} {time}", "3adi commande {p} {pers}", "N7eb ncommander tawa",
                    "Brabi n7eb {p} {s} {c}", "Je veux commander {p}", "Kamali wa7da {p}", "N7eb na5ou {p} {time}",
                    "A3tini menou {c}"],
        "ar": ["نحب نعدي كموند {p}", "نحب نشري {p} {c} {pol}", "أعطيني كعبة {p}", "نحب نكوموندي", "بلاهي نحب {p} {s}",
               "سجل طلبية {p}"],
        "fr": ["Je veux commander un {p}", "Je souhaite acheter ce {p} {c}", "Puis-je commander ?",
               "Je passe commande pour un {p} {adj}"],
        "en": ["I want to order a {p}", "I would like to buy {p} {c}", "Can I order this {p}?",
               "Place an order for {p}"]
    },
    "ASK_PRICE": {
        "arabizi": ["B9adeh {p} {pol} ?", "Soum {p} {adj} {pers} ?", "Brabi 9adeh ya3mel {p} {time} ?",
                    "3afak b9adeh ?", "Price mta3 {p} ?", "Ha3tini soum {p}", "9adeh soumou {p} {c} ?",
                    "{p} hetha b9adeh ?", "C'est à combien ?", "9olli soum 3aychek"],
        "ar": ["بقداش {p} {pol} ؟", "شنوا سوم {p} ؟", "كم سعر {p} {adj} ؟", "اعطيني سوم هاذي", "قداش تعمل هذي ؟",
               "سومها بربي ؟"],
        "fr": ["C'est combien le {p} {pol} ?", "Quel est le prix du {p} {pers} ?", "Prix svp", "Ça coûte combien {p} ?",
               "Combien pour le {p} {adj} ?"],
        "en": ["How much is the {p}?", "What is the price of {p}?", "Price please", "Cost of {p}?"]
    },
    "ASK_AVAILABILITY": {
        "arabizi": ["Famma menou {p} {pol} ?", "Dispo 3andkom {p} {time} ?", "Mazel famma {p} {c} ?",
                    "Mawjoud fi {c} ?", "3andkom taille {s} ?", "Est-ce que famma ?", "Dispo ou pas ?", "Mazel 5aled ?",
                    "Famma stock {p} ?"],
        "ar": ["موجود منو {p} {pol} ؟", "فما منو {p} ؟", "مازال متوفر ؟", "عندكم مقاس {s} ؟", "هل متوفر في {c} ؟"],
        "fr": ["Est-ce disponible {p} {pol} ?", "En stock {pers} ?", "Il en reste ?", "Dispo en taille {s} ?",
               "Vous avez encore du {p} ?"],
        "en": ["Is it available {p} {pol} ?", "In stock ?", "Is the {p} available?", "Do you have size {s}?"]
    },
    "ASK_DELIVERY": {
        "arabizi": ["Wa9tech tousel {loc} ?", "Kifech yjini l colis {pol} ?", "Famma livraison l {loc} ?",
                    "9adech ta3mel livraison {time} ?", "Waqtétch livraison {p} ?", "Twaslou l {loc} {pol} ?",
                    "Livraison gratuite {pers} ?", "Chnowa délai livraison {loc} ?"],
        "ar": ["وقتاش توصل {loc} ؟", "كيفاش التوصيل {pol} ؟", "فما توصيل ل{loc} ؟", "قداش حق التوصيل ؟",
               "وقتاش يوصل الكولي {time} ؟"],
        "fr": ["Quand est la livraison {loc} ?", "Livraison à {loc} {pol} ?", "Frais de port {p} ?",
               "Combien de temps pour livrer {time} ?", "Vous livrez à domicile {pers} ?"],
        "en": ["When is the delivery {loc}?", "Do you ship to {loc} {pol}?", "Shipping cost {p}?",
               "How long does delivery take {time}?"]
    },
    "ASK_LOCATION": {
        "arabizi": ["Winou el ma7al {pol} ?", "Winja local {pers} ?", "Localisation fin {time} ?",
                    "Win tosknou {pol} ?", "Adresse svp"],
        "ar": ["وين المحل {pol} ؟", "وين جا اللوكال ؟", "العنوان وين {pers} ؟", "وين تسكنو ؟"],
        "fr": ["Où est votre boutique {pol} ?", "L'adresse svp {pers} ?", "Vous êtes situés où ?"],
        "en": ["Where is the shop {pol} ?", "Address please ?", "Where are you located?"]
    },
    "ASK_DISCOUNT": {
        "arabizi": ["Famma solde {pol} ?", "Sa3edna fi soum {pers}", "Famma remise {p} ?", "A3melli soum behi {time}",
                    "Dernier prix ?"],
        "ar": ["فما صولد {pol} ؟", "ساعدنا في السوم", "فما تخفيض ؟", "اعملي سوم باهي"],
        "fr": ["Y a-t-il des soldes {pol} ?", "Une petite réduction {pers} ?", "C'est votre dernier prix ?"],
        "en": ["Any discounts {pol} ?", "Is there a sale ?", "Best price?"]
    },
    "ASK_DETAILS": {
        "arabizi": ["Chnowa tissu mte3ou {p} ?", "Coton wala polyester {pol} ?", "Qualité behia {pers} ?",
                    "Made in win {p} ?", "Original wala copie ?"],
        "ar": ["شنوا القماش {p} ؟", "قطن ولا بوليستر ؟", "سلعة باهية ؟", "صنع وين ؟"],
        "fr": ["C'est quelle matière {p} ?", "C'est du coton {pol} ?", "Bonne qualité ?", "Fabriqué où ?"],
        "en": ["What fabric is it ?", "Is it cotton ?", "Good quality?"]
    },
    "ASK_ADVICE": {
        "arabizi": ["Chnowa tansa7ni {pol} ?", "Ama 5ir za3ma {p} ?", "A7sen 7aja 3andkom {pers} ?",
                    "N7eb 7aja 7louwa {time}", "Bech tans7ouni ?"],
        "ar": ["باش تنصحني {pol} ؟", "أما خير زعمة ؟", "أحسن حاجة عندكم ؟"],
        "fr": ["Que me conseillez-vous {pol} ?", "Lequel est mieux ?", "Votre meilleur produit ?"],
        "en": ["What do you recommend {pol} ?", "Which one is better ?", "Your best product?"]
    },
    "TRACK_ORDER": {
        "arabizi": ["Winou l colis {pol} ?", "Mawosletch l tawa {pers}", "3andou barcha retard {p}",
                    "Wa9tech yjini {time} ?", "Suivi de commande"],
        "ar": ["وينو الكولي {pol} ؟", "ما وصلتش لتو", "عندها برشا روتار", "وقتاش تجيني ؟"],
        "fr": ["Où est mon colis {pers} ?", "Pas encore reçu {time}", "C'est en retard", "Quand ça arrive ?"],
        "en": ["Where is my package {pol} ?", "Not received yet", "It's late"]
    },
    "COMPLAINT": {
        "arabizi": ["Sra9 {pol}", "Voleurs {pers}", "Arnaque {p}", "Service 0", "Sel3a 5ayba",
                    "Passili responsable {time}", "Ma wseletch", "Mawosletch", "Produit moche", "Mouch kima fil photo",
                    "Ghlottou fi l couleur", "Raj3ouli flousi"],
        "ar": ["سراق", "لصوص", "تحيل {pers}", "ما وصلتش", "سلعة خايبة", "رجعولي فلوسي"],
        "fr": ["Voleurs", "C'est une arnaque {pol}", "Service nul", "Mauvaise qualité", "Je veux parler au chef"],
        "en": ["Thieves", "It's a scam", "Bad service {pers}", "Bad quality"]
    },
    "CONFIRM_DENY": {
        "arabizi": ["Ey {pol}", "Oui {pers}", "Le {pol}", "Non {pers}", "C'est bon {time}", "D'accord {pol}", "Validé",
                    "Batalna", "Confirmé", "Annulé", "Ok mela"],
        "ar": ["إي {pol}", "نعم {pers}", "لا {pol}", "بطلت", "موافق {time}", "تم", "أكيد", "لا شكرا"],
        "fr": ["Oui {pol}", "Non {pers}", "D'accord {time}", "C'est bon", "Je confirme", "J'annule"],
        "en": ["Yes {pol}", "No {pers}", "Okay {time}", "Confirm", "Cancel", "Sure"]
    },
    "CANCEL_ORDER": {
        "arabizi": ["N7eb nannuli {pol}", "N7eb nbatel {pers}", "Fasa5 commande {time}", "Sayé ma 3adech n7eb {pol}",
                    "Annule commande {p}", "Supprimilha {time}", "Batalet {pol}"],
        "ar": ["نحب نلغي {pol}", "بطلنا {pers}", "فسخ الكموند {time}", "صايي معادش نحب"],
        "fr": ["Je veux annuler {pol}", "Annuler la commande {time}", "Laissez tomber {pers}", "Supprimer ma commande"],
        "en": ["Cancel order {pol}", "I want to cancel {time}", "Stop the order"]
    },
    "GREETING": {
        "arabizi": ["3aslema {pers}", "Slm {pol}", "Ahla {pers}", "Sbi7 ennour", "Bonjouuur {pers}", "Coucou {pol}",
                    "Salem {pers}", "Hi {pers}", "Hello {pol}", "Marhbe bik", "3aslema {time}"],
        "ar": ["عسلامة {pers}", "سلام {pol}", "أهلا", "صباح النور", "مرحبا"],
        "fr": ["Bonjour {pers}", "Salut {pol}", "Coucou {pers}", "Bonsoir {pol}", "Hey"],
        "en": ["Hello {pers}", "Hi {pol}", "Good morning"]
    },
    "INFORM_INFO": {
        "arabizi": ["Taille {s}", "Couleur {c}", "Fi {loc}", "Tel 22555...", "Nom Foulen", "Hetha {c}", "Num 98...",
                    "En {c}", "{p} {s}"],
        "ar": ["مقاس {s}", "لون {c}", "في {loc}", "هاتف 22...", "إسمي فلان", "هذا {c}"],
        "fr": ["Taille {s}", "En {c}", "À {loc}", "Mon tel 22...", "Je m'appelle X"],
        "en": ["Size {s}", "Color {c}", "In {loc}", "Phone 22..."]
    },
    "NOISE": {
        "arabizi": ["Hhhh {pers}", "Mdr {pol}", "Lol", "Mabrouk", "Up", "Prix", "??", "Nice", "Merci", "Mercii", "Thx",
                    "Aychk", "Ok merci", "Forza CA", "Taraji"],
        "ar": ["هههه", "مبروك", "شكرا", "يعطيك الصحة"],
        "fr": ["Mdr", "Lol", "Super", "Merci", "Merci beaucoup", "Cimer"],
        "en": ["Lol", "Lmao", "Nice", "Thanks", "Thank you"]
    }
}


# --- 6. MOTEUR DE GÉNÉRATION ---

def get_random_element(lst):
    return random.choice(lst)


def generate_dataset():
    final_data = []
    print(f"🚀 Génération V5 Finale ({SAMPLES_PER_INTENT} phrases/intention)...")

    for intent, langs in templates.items():
        unique_sentences = set()
        attempts = 0

        # On insiste pour trouver des phrases uniques
        while len(unique_sentences) < SAMPLES_PER_INTENT and attempts < SAMPLES_PER_INTENT * 50:
            attempts += 1

            # Choix langue & Template
            lang = random.choice(list(langs.keys()))
            template = random.choice(langs[lang])

            # Vocabulaire
            lang_key = "tn" if lang == "arabizi" else lang
            v = vocab.get(lang_key, vocab["tn"])
            common = vocab["common"]

            try:
                # 1. Remplissage
                raw_sentence = template.format(
                    p=get_random_element(v.get("p", [""])),
                    c=get_random_element(v.get("c", [""])),
                    s=get_random_element(v.get("s", [""])),
                    loc=get_random_element(v.get("loc", [""])),
                    adj=get_random_element(v.get("adj", [""])),
                    pol=get_random_element(common["pol"]),
                    pers=get_random_element(common["pers"]),
                    time=get_random_element(common["time"])
                )

                # 2. Nettoyage initial
                cleaned = clean_text(raw_sentence)

                # 3. Génération des variantes
                # A. Version Standard
                unique_sentences.add(apply_style_variation(cleaned))

                # B. Version SLANG (Injections cmd, kdh, fma...)
                slang_version = inject_tunisian_slang(cleaned)
                if slang_version != cleaned:
                    unique_sentences.add(apply_style_variation(slang_version))

                # C. Version Normalisée (n7eb -> nheb) - Uniquement pour Arabizi
                if lang == "arabizi":
                    normalized = normalize_arabizi_numbers(cleaned)
                    if normalized != cleaned:
                        unique_sentences.add(apply_style_variation(normalized))

            except Exception:
                continue

        # Stockage
        for s in unique_sentences:
            final_data.append({"text": s, "label": intent})

        print(f"  -> {intent} : {len(unique_sentences)} phrases.")

    # Mélange et Sauvegarde
    random.shuffle(final_data)

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(final_data, f, ensure_ascii=False, indent=2)

    print(f"\n✅ TERMINÉ ! Fichier '{OUTPUT_FILE}' généré avec succès.")


if __name__ == "__main__":
    generate_dataset()