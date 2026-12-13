from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from transformers import pipeline
import torch
import os

# --- Configuration ---
MODEL_PATH = "models/tunbert_v3"  # produit par le notebook d'entraînement
DEVICE = 0 if torch.cuda.is_available() else -1

app = FastAPI(title="TunBERT Intent Classifier", version="1.0.0")

# --- Global Model Variable ---
classifier = None

# --- Schemas ---
class PredictRequest(BaseModel):
    text: str

class PredictResponse(BaseModel):
    label: str
    score: float

# --- Events ---
@app.on_event("startup")
async def load_model():
    global classifier
    print(f"🚀 Loading model from {MODEL_PATH}...")
    try:
        classifier = pipeline(
            "text-classification", 
            model=MODEL_PATH, 
            tokenizer=MODEL_PATH,
            device=DEVICE
        )
        print("✅ Model loaded successfully!")
    except Exception as e:
        print(f"❌ Failed to load model: {e}")
        # We don't exit here so the app can start and report health, 
        # but predict calls will fail.

# --- Endpoints ---
@app.get("/")
def read_root():
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/docs")

@app.get("/health")
def health_check():
    return {"status": "ok", "model_loaded": classifier is not None}

@app.post("/predict", response_model=PredictResponse)
async def predict(request: PredictRequest):
    if classifier is None:
        raise HTTPException(status_code=503, detail="Model not initialized")
    
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="Empty text provided")

    try:
        # Pipeline returns a list of dicts: [{'label': 'LABEL_X', 'score': 0.99}]
        result = classifier(request.text)[0]
        return PredictResponse(label=result['label'], score=result['score'])
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

# --- Development Server ---
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
