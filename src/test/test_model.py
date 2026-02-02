"""
🧪 Script de Test du Modèle TunBERT v1
======================================
Évalue les performances du modèle sur différents cas de test.
"""

import torch
import json
import sys
from pathlib import Path
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import pandas as pd
import numpy as np

# ==========================================
# 1. CONFIGURATION
# ==========================================
MODEL_PATH = Path(__file__).parent.parent / "models" / "tunbert_v1"
TEST_DATA_PATH = Path(__file__).parent.parent / "data" / "manual" / "train_v4_final.json"

print("=" * 60)
print("🧪 TEST DU MODÈLE TUNBERT V1")
print("=" * 60)

# ==========================================
# 2. CHARGEMENT DU MODÈLE
# ==========================================
print("\n📂 Chargement du modèle...")
try:
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)
    model.eval()
    
    # Utiliser GPU si disponible
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(device)
    print(f"   ✅ Modèle chargé sur {device}")
    print(f"   📊 Classes: {list(model.config.label2id.keys())}")
except Exception as e:
    print(f"   ❌ Erreur: {e}")
    sys.exit(1)

# ==========================================
# 3. FONCTION DE PRÉDICTION
# ==========================================
def predict(text: str, return_confidence: bool = True):
    """Prédit la classe d'intention pour un texte donné."""
    inputs = tokenizer(
        text, 
        return_tensors="pt", 
        padding=True, 
        truncation=True,
        max_length=128
    ).to(device)
    
    with torch.no_grad():
        outputs = model(**inputs)
        probs = torch.softmax(outputs.logits, dim=-1)
        confidence, predicted = torch.max(probs, dim=-1)
    
    label = model.config.id2label[predicted.item()]
    
    if return_confidence:
        return label, confidence.item()
    return label


def predict_batch(texts: list, batch_size: int = 32):
    """Prédiction par batch pour de gros volumes."""
    all_predictions = []
    all_confidences = []
    
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        inputs = tokenizer(
            batch,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=128
        ).to(device)
        
        with torch.no_grad():
            outputs = model(**inputs)
            probs = torch.softmax(outputs.logits, dim=-1)
            confidences, predictions = torch.max(probs, dim=-1)
        
        all_predictions.extend([model.config.id2label[p.item()] for p in predictions])
        all_confidences.extend(confidences.cpu().numpy().tolist())
    
    return all_predictions, all_confidences


# ==========================================
# 4. CAS DE TEST MANUELS (STRESS TEST)
# ==========================================
STRESS_TEST_CASES = [
    # --- ASK_PRICE ---
    ("b9adech", "ASK_PRICE"),
    ("chhal etthaman", "ASK_PRICE"),
    ("prix svp", "ASK_PRICE"),
    ("c combien", "ASK_PRICE"),
    ("بقداش", "ASK_PRICE"),
    ("soum 5ouya", "ASK_PRICE"),
    
    # --- ORDER_PRODUCT ---
    ("n7eb nechri", "ORDER_PRODUCT"),
    ("je veux commander", "ORDER_PRODUCT"),
    ("نحب نشري", "ORDER_PRODUCT"),
    ("ab3athli 2", "ORDER_PRODUCT"),
    ("je prends ça", "ORDER_PRODUCT"),
    
    # --- ASK_AVAILABILITY ---
    ("fama stock", "ASK_AVAILABILITY"),
    ("dispo", "ASK_AVAILABILITY"),
    ("موجود", "ASK_AVAILABILITY"),
    ("il en reste", "ASK_AVAILABILITY"),
    ("mazel fama", "ASK_AVAILABILITY"),
    
    # --- ASK_DELIVERY ---
    ("livraison tunis", "ASK_DELIVERY"),
    ("wa9tech yousel", "ASK_DELIVERY"),
    ("frais livraison", "ASK_DELIVERY"),
    ("توصيل", "ASK_DELIVERY"),
    
    # --- ASK_LOCATION ---
    ("win l boutique", "ASK_LOCATION"),
    ("adresse svp", "ASK_LOCATION"),
    ("وين المحل", "ASK_LOCATION"),
    ("c'est ou", "ASK_LOCATION"),
    
    # --- ASK_DISCOUNT ---
    ("na9esli", "ASK_DISCOUNT"),
    ("trop cher", "ASK_DISCOUNT"),
    ("ساعدني", "ASK_DISCOUNT"),
    ("remise svp", "ASK_DISCOUNT"),
    ("sa3edni 5ouya", "ASK_DISCOUNT"),
    
    # --- COMPLAINT ---
    ("produit cassé", "COMPLAINT"),
    ("arnaque", "COMPLAINT"),
    ("رجعلي فلوسي", "COMPLAINT"),
    ("ma wesletch", "COMPLAINT"),
    ("refund", "COMPLAINT"),
    
    # --- CANCEL_ORDER ---
    ("annuler commande", "CANCEL_ORDER"),
    ("ba7alet", "CANCEL_ORDER"),
    ("بطلت", "CANCEL_ORDER"),
    ("cancel please", "CANCEL_ORDER"),
    
    # --- NOISE ---
    ("salam", "NOISE"),
    ("bonjour", "NOISE"),
    ("merci", "NOISE"),
    ("عسلامة", "NOISE"),
    ("ok", "NOISE"),
    ("cv", "NOISE"),
]

print("\n" + "=" * 60)
print("📋 STRESS TEST (Cas Manuels)")
print("=" * 60)

correct = 0
errors = []

for text, expected in STRESS_TEST_CASES:
    predicted, confidence = predict(text)
    is_correct = predicted == expected
    
    if is_correct:
        correct += 1
        status = "✅"
    else:
        status = "❌"
        errors.append({
            "text": text,
            "expected": expected,
            "predicted": predicted,
            "confidence": f"{confidence:.2%}"
        })
    
    print(f"   {status} '{text[:30]:<30}' → {predicted:<18} (conf: {confidence:.2%}) [attendu: {expected}]")

stress_accuracy = correct / len(STRESS_TEST_CASES)
print(f"\n📊 Résultat Stress Test: {correct}/{len(STRESS_TEST_CASES)} ({stress_accuracy:.1%})")

if errors:
    print(f"\n⚠️ {len(errors)} erreurs détectées:")
    for err in errors[:5]:
        print(f"   - '{err['text']}': prédit {err['predicted']} au lieu de {err['expected']}")


# ==========================================
# 5. TEST SUR DATASET COMPLET (si disponible)
# ==========================================
if TEST_DATA_PATH.exists():
    print("\n" + "=" * 60)
    print("📊 ÉVALUATION SUR DATASET COMPLET")
    print("=" * 60)
    
    with open(TEST_DATA_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Échantillonner si trop gros
    if len(data) > 5000:
        import random
        random.seed(42)
        data = random.sample(data, 5000)
        print(f"   📝 Échantillon: 5000 / {len(data)} exemples")
    
    texts = [item['text'] for item in data]
    true_labels = [item['label'] for item in data]
    
    print(f"   📂 {len(texts)} exemples chargés")
    print("   ⏳ Prédiction en cours...")
    
    predictions, confidences = predict_batch(texts)
    
    # Métriques
    accuracy = accuracy_score(true_labels, predictions)
    avg_confidence = np.mean(confidences)
    
    print(f"\n📈 RÉSULTATS:")
    print(f"   • Accuracy globale: {accuracy:.2%}")
    print(f"   • Confiance moyenne: {avg_confidence:.2%}")
    
    # Rapport de classification
    print("\n📋 Rapport par classe:")
    print(classification_report(true_labels, predictions, zero_division=0))
    
    # Matrice de confusion (optionnelle)
    labels = sorted(set(true_labels))
    cm = confusion_matrix(true_labels, predictions, labels=labels)
    print("\n🔢 Matrice de Confusion:")
    print(pd.DataFrame(cm, index=labels, columns=labels).to_string())

else:
    print(f"\n⚠️ Dataset non trouvé: {TEST_DATA_PATH}")


# ==========================================
# 6. TEST INTERACTIF
# ==========================================
print("\n" + "=" * 60)
print("💬 MODE INTERACTIF")
print("   Tapez une phrase pour tester (ou 'quit' pour quitter)")
print("=" * 60)

while True:
    try:
        user_input = input("\n> ").strip()
        if user_input.lower() in ['quit', 'exit', 'q']:
            break
        if not user_input:
            continue
            
        label, confidence = predict(user_input)
        
        # Indicateur de confiance
        if confidence > 0.9:
            conf_icon = "🟢"
        elif confidence > 0.7:
            conf_icon = "🟡"
        else:
            conf_icon = "🔴"
        
        print(f"   {conf_icon} {label} (confiance: {confidence:.1%})")
        
    except KeyboardInterrupt:
        break

print("\n👋 Test terminé.")
