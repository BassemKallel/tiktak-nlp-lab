import json
import random
import re
import os

# ==========================================
# 1. CONFIGURATION
# ==========================================
INPUT_FILE = "data/manual/train_v6_test.json"  # Ensure this matches your generator output
OUTPUT_FILE = "data/manual/train_v6_ultimate.json"


# ==========================================
# 2. THE ARABIZI-SAFE NORMALIZER
# ==========================================
def normalize_tunisian_v2(text):
    if not isinstance(text, str): return ""
    text = text.lower()

    # Shielding Numbers (Phones, Math, Sizes)
    # We protect these so the AI doesn't think they are Arabizi letters
    phones = re.findall(r'\b[23459]\d{7}\b', text)
    for i, p in enumerate(phones): text = text.replace(p, f"__PHONE_{i}__")

    maths = re.findall(r'\b\d+[\+\d]*[dt|د]?\b', text)
    for i, m in enumerate(maths): text = text.replace(m, f"__MATH_{i}__")

    # PROTECT THE VERSION TAGS (v1, v2, etc.)
    versions = re.findall(r'\bv\d+\b', text)
    for i, v in enumerate(versions): text = text.replace(v, f"__VER_{i}__")

    # SCRIPT CLEANING
    # We keep letters, Arabic, and numbers 2, 3, 5, 7, 9 (The Arabizi Alphabet)
    # We REMOVE other symbols that cause confusion
    text = re.sub(r"[إأآا]", "ا", text)
    text = re.sub(r"ة", "ه", text)
    text = re.sub(r"(.)\1{2,}", r"\1", text)  # Remove stretching (3asssslema -> 3aslema)

    # This regex is the secret: it keeps the numbers used as letters
    text = re.sub(r"[^a-z\u0600-\u06FF23579\s\+]", " ", text)

    # Restore protected patterns
    for i, v in enumerate(versions): text = text.replace(f"__VER_{i}__", v)
    for i, m in enumerate(maths): text = text.replace(f"__MATH_{i}__", m)
    for i, p in enumerate(phones): text = text.replace(f"__PHONE_{i}__", p)

    return " ".join(text.split()).strip()


# ==========================================
# 3. ULTIMATE PATCH LOGIC
# ==========================================
def apply_v5_ultimate_patch():
    try:
        if not os.path.exists(INPUT_FILE):
            print(f"❌ Error: {INPUT_FILE} not found!")
            return

        with open(INPUT_FILE, 'r', encoding='utf-8') as f:
            dataset = json.load(f)
        print(f"📂 Dataset Loaded: {len(dataset)} samples.")
    except Exception as e:
        print(f"⚠️ Error loading file: {e}")
        return

    new_data = []

    # --- A. COMPLAINTS (Hard Examples) ---
    # We add these multiple times so the model "memorizes" them
    complaints = [
        "raja3li flousi", "sra9touni", "arnaque barcha", "sel3a 5ayba barcha",
        "mouch kima fi tsawer", "ghacha", "ta7ayoul", "ma rja3louch l'avance"
    ]
    for text in complaints:
        for i in range(15):  # 15x weight for critical phrases
            new_data.append({"text": normalize_tunisian_v2(f"{text} v_p{i}"), "label": "COMPLAINT"})

    # --- B. GIVE_LOCATION (Hard Examples) ---
    locations = [
        "hani fi hay el khadhra", "bahtha el jema3", "fi nahj errawda",
        "noskon fi tounes", "addressi hya", "fi centre ville"
    ]
    for text in locations:
        for i in range(10):
            new_data.append({"text": normalize_tunisian_v2(f"{text} v_p{i}"), "label": "GIVE_LOCATION"})

    # --- C. NOISE/GREETING REINFORCEMENT ---
    noise = [
        "cv", "ok", "merci", "taraji ya dawla", "forza ca", "hahaha", "lol", "bjr"
    ]
    for text in noise:
        for i in range(10):
            new_data.append({"text": normalize_tunisian_v2(f"{text} v_p{i}"), "label": "NOISE"})

    # Fusion and Final Shuffle
    print(f"💉 Injecting {len(new_data)} high-priority semantic patches...")
    dataset.extend(new_data)
    random.shuffle(dataset)

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(dataset, f, ensure_ascii=False, indent=4)

    print(f"✅ ULTIMATE PATCH COMPLETE!")
    print(f"🚀 Final Dataset Size: {len(dataset)} phrases.")
    print(f"📂 File saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    apply_v5_ultimate_patch()