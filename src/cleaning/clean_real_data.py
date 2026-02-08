import pandas as pd
import re
import argparse
import os

# ==========================================
# CONSTANTS & PATTERNS
# ==========================================

# 1. PHONE NUMBERS
# Matches Tunisian numbers: 8 digits starting with 2,4,5,9,3,7, or 9
# Handles optional +216 and spaces/dots/dashes between digits
# Ex: 20 123 456, 55-555-555, 98.000.000
PHONE_PATTERN = r'(?:\+216\s?)?\b[245937]\d{1}[-\s\.]?\d{3}[-\s\.]?\d{3}\b'

# 2. ADDRESSES (Heuristic)
# Matches common address identifiers followed by text
ADDRESS_KEYWORDS = [
    r'\b(?:rue|av|avenue|bd|boulevard|route|impasse|cité|cite|zone|zi|z\.i)\b',
    r'\bà\s+(?:tunis|sfax|sousse|nabeul|bizerte|gabes|ariana|ben arous|monastir|mahdia|kairouan)\b',
    r'\b(?:ariana|tunis|sfax|sousse|bizerte)\s+\d{4}\b' # City + Zip
]
ADDRESS_PATTERN = r'|'.join(ADDRESS_KEYWORDS)

# 3. NAMES (Very Basic Heuristic)
# Matches "M." or "Mme" or "Mr" followed by Capitalized words
# This is conservative to avoid false positives (removing valid capitalized words)
NAME_PATTERN = r'\b(?:monsieur|madame|m\.|mme|mr|mlle)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\b'


def clean_pii(text):
    """
    Masks PII (Phone, Address, Name) in the text.
    """
    if not isinstance(text, str):
        return ""
    
    # 1. Mask Phones
    text = re.sub(PHONE_PATTERN, '__PHONE__', text)
    
    # 2. Mask Generic Addresses (Simple keyword based)
    # Note: This is aggressive if checks for just city names, so we stick to specific patterns
    # We can also mask specific complex address structures if detected
    text = re.sub(ADDRESS_PATTERN, '__ADDRESS__', text, flags=re.IGNORECASE)

    # 3. Mask Names (Contextual)
    text = re.sub(NAME_PATTERN, '__NAME__', text, flags=re.IGNORECASE)
    
    return text

def clean_text_basic(text):
    """
    Basic whitespace cleaning and normalization.
    """
    if not isinstance(text, str):
        return ""
    
    # Replace multiple spaces with single space
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def process_file(input_path, output_path):
    print(f"🚀 Loading data from {input_path}...")
    
    # Load data
    try:
        # Attempt to read with default, if fails try python engine for more robust parsing
        df = pd.read_csv(input_path, on_bad_lines='skip', engine='python')
    except Exception as e:
        print(f"❌ Error reading CSV: {e}")
        return

    print(f"📊 Initial shape: {df.shape}")
    
    # Check if 'text' column exists
    if 'text' not in df.columns:
        # Try to infer if the first column is text
        print("⚠️ 'text' column not found. Using the first column as 'text'.")
        df.rename(columns={df.columns[0]: 'text'}, inplace=True)

    # 1. Drop Empty/NaN
    df = df.dropna(subset=['text'])
    df['text'] = df['text'].astype(str).str.strip()
    df = df[df['text'] != '']
    print(f"📉 After dropping empty lines: {df.shape}")

    # 2. Drop Short Messages (Junk)
    # Keep "Oui", "Non", "Ok" etc, but remove single chars unless digits
    # Filter: length < 2 and not digit
    df = df[~((df['text'].str.len() < 2) & (~df['text'].str.isnumeric()))]
    print(f"📉 After dropping short junk: {df.shape}")

    # 3. Apply PII Masking
    print("Locked and loaded cleaning engines... 🧹")
    df['cleaned_text'] = df['text'].apply(clean_pii).apply(clean_text_basic)

    # 4. Drop Duplicates (on cleaned text)
    df = df.drop_duplicates(subset=['cleaned_text'])
    print(f"📉 After dropping duplicates: {df.shape}")

    # Sample check
    print("\n👀 Sample Cleaned Data:")
    print(df[['text', 'cleaned_text']].sample(10).to_string())

    # Save
    # Save only the cleaned text, or both? Usually needed just cleaned text for training.
    # Let's save just the cleaned text to match the requested output format of "dataset"
    final_df = df[['cleaned_text']].rename(columns={'cleaned_text': 'text'})
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    final_df.to_csv(output_path, index=False)
    print(f"\n✅ Saved cleaned dataset to {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Clean real conversation dataset")
    parser.add_argument("--input", required=True, help="Path to input CSV")
    parser.add_argument("--output", required=True, help="Path to output CSV")
    
    args = parser.parse_args()
    
    process_file(args.input, args.output)
