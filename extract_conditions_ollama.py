import pandas as pd
import requests
import json
import time
import os
import sys
from concurrent.futures import ThreadPoolExecutor

# Configuration
DEFAULT_INPUT_FILE = 'pubmed_filtered_combined.xlsx'
# OUTPUT_FILE = 'pubmed_annotated_final.xlsx' # Dynamic
MODEL_NAME = 'gpt-oss:20b'
OLLAMA_API_URL = "http://localhost:11434/api/generate"
BATCH_SIZE = 4  # Number of abstracts to send in one query
SAVE_INTERVAL = 50  # Save every N rows processed

def query_ollama_batch(abstracts_batch):
    """
    Sends a batch of abstracts to Ollama and expects a JSON response.
    abstracts_batch: List of tuples (index, text)
    """
    
    # Construct structured prompt
    items_str = ""
    for idx, text in abstracts_batch:
        # Truncate text if too long to fit in context. With 50 items, keep this small (~150-200 chars)
        clean_text = str(text).replace("\n", " ")
        items_str += f"ID: {idx}\nAbstract: {clean_text}\n\n"

    system_instruction = (
        "You are a medical taxonomy normalization engine for a Red Light Therapy evidence database.\n"
        "Your job is to take a raw abstract and output a SINGLE normalized JSON object describing the primary condition.\n"
        "You MUST follow ALL rules exactly.\n\n"
        "--------------------------------------------------\n"
        "ALLOWED condition_type (pick ONE only):\n"
        "- disease\n"
        "- symptom\n"
        "- process\n"
        "- functional_state\n\n"
        "Priority if ambiguous: disease > symptom > process > functional_state\n\n"
        "--------------------------------------------------\n"
        "ALLOWED primary_category (pick ONE only):\n"
        "1. Skin & Dermatology\n"
        "2. Hair & Scalp\n"
        "3. Musculoskeletal (Joints, Muscles, Bones)\n"
        "4. Pain Management\n"
        "5. Inflammation & Injury Recovery\n"
        "6. Neurological & Nerve Health\n"
        "7. Mental Health, Sleep & Cognitive Function\n"
        "8. Oral, Dental & ENT\n"
        "9. Circulation, Metabolic & Systemic Health\n"
        "10. Eye & Sensory (Restricted / Clinical Use)\n\n"
        "--------------------------------------------------\n"
        "BLACKLIST (MUST NOT appear as condition_name):\n"
        "- photobiomodulation, red light therapy, low level laser therapy, laser therapy\n"
        "If input matches blacklist → output: { \"reject\": true, \"reason\": \"intervention_not_condition\" }\n\n"
        "--------------------------------------------------\n"
        "CATEGORY ASSIGNMENT RULES:\n"
        "1. If condition_type == disease: Assign category by PRIMARY affected system.\n"
        "2. If condition_type == symptom:\n"
        "   - Any pain → Pain Management\n"
        "   - Sleep, fatigue, cognition → Mental Health, Sleep & Cognitive Function\n"
        "   - Eye irritation/dryness → Eye & Sensory\n"
        "3. If condition_type == process:\n"
        "   - Healing, recovery, inflammation → Inflammation & Injury Recovery\n"
        "   - Regeneration of nerves → Neurological & Nerve Health\n"
        "4. If condition_type == functional_state:\n"
        "   - Mental/cognitive → Mental Health, Sleep & Cognitive Function\n"
        "   - Performance/endurance/metabolic → Circulation, Metabolic & Systemic Health\n\n"
        "--------------------------------------------------\n"
        "SECONDARY TAG RULES:\n"
        "- Secondary tags are OPTIONAL. Use only lowercase single-word tags.\n"
        "- Allowed tags (non-exhaustive): pain, inflammation, cosmetic, recovery, chronic, acute, experimental, neurological, skin, joint, muscle\n"
        "DO NOT repeat the primary category as a secondary tag.\n\n"
        "--------------------------------------------------\n"
        "OUTPUT FORMAT (STRICT JSON LIST):\n"
        "For batch processing, return a LIST of objects. Example:\n"
        "[{\n"
        "  \"id\": 123,\n"
        "  \"condition_name\": \"Alzheimer’s disease\",\n"
        "  \"condition_type\": \"disease\",\n"
        "  \"primary_category\": \"Neurological & Nerve Health\",\n"
        "  \"secondary_tags\": [\"chronic\"]\n"
        "}]\n"
    )

    prompt = f"{system_instruction}\n\nRunning items:\n{items_str}\nJSON Output:"

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        # "format": "json" # Removed strict json mode to avoid empty responses
    }

    try:
        response = requests.post(OLLAMA_API_URL, json=payload, timeout=120)
        response.raise_for_status()
        # Debug: print full response keys
        # print("DEBUG keys:", response.json().keys())
        result = response.json().get('response', '')
        if not result:
             print(f"DEBUG: Empty response content. Full JSON: {response.json()}")
        return result
    except Exception as e:
        print(f"Error querying Ollama: {e}")
        return None

def main(input_file):
    if not os.path.exists(input_file):
        print(f"Input file {input_file} not found.")
        return

    # Derive output filename
    base, ext = os.path.splitext(input_file)
    output_file = f"{base}_annotated.xlsx"

    print(f"Loading {input_file}...")
    try:
        if input_file.lower().endswith('.csv'):
             df = pd.read_csv(input_file)
        else:
             df = pd.read_excel(input_file)
    except Exception as e:
        print(f"Error reading file: {e}")
        return
    
    # Add new columns if they don't exist
    if 'Predicted_Condition' not in df.columns:
        df['Predicted_Condition'] = None
    if 'Predicted_Category' not in df.columns:
        df['Predicted_Category'] = None
    if 'Condition_Type' not in df.columns:
        df['Condition_Type'] = None
    if 'Secondary_Tags' not in df.columns:
        df['Secondary_Tags'] = None

    print(f"Processing {len(df)} rows in batches of {BATCH_SIZE}...")

    # Identify rows that need processing (where Condition is null)
    # For testing, we can limit processing or resume where left off
    # rows_to_process = df[df['Predicted_Condition'].isnull()] # Uncomment to resume
    #rows_to_process = df.head(1000) # Process first 1000 rows only
    
    # Create batches
    rows_to_process = df
    indices = rows_to_process.index.tolist()
    batches = [indices[i:i + BATCH_SIZE] for i in range(0, len(indices), BATCH_SIZE)]

    start_time = time.time()
    
    for i, batch_indices in enumerate(batches):
        batch_data = []
        for idx in batch_indices:
            batch_data.append((idx, df.at[idx, 'Abstract']))

        print(f"Processing batch {i+1}/{len(batches)} (IDs: {batch_indices[0]}-{batch_indices[-1]})...")
        
        response_json_str = query_ollama_batch(batch_data)
        print(f"DEBUG: Raw Response from LLM:\n{response_json_str}\n")
        
        if response_json_str:
            try:
                # Attempt to find the JSON list in the response
                start = response_json_str.find('[')
                end = response_json_str.rfind(']') + 1
                if start != -1 and end != -1:
                    json_str = response_json_str[start:end]
                    parsed_results = json.loads(json_str)
                    
                    # Map results back to DataFrame
                    for item in parsed_results:
                        idx = item.get('id')
                        if idx in batch_indices:
                            if item.get('reject'):
                                df.at[idx, 'Predicted_Condition'] = "REJECTED"
                            else:
                                cond_name = item.get('condition_name')
                                if cond_name:
                                    # Normalize to Title Case to avoid duplicates like 'psoriasis' vs 'Psoriasis'
                                    cond_name = str(cond_name).strip().title()
                                
                                df.at[idx, 'Predicted_Condition'] = cond_name
                                df.at[idx, 'Predicted_Category'] = item.get('primary_category')
                                df.at[idx, 'Condition_Type'] = item.get('condition_type')
                                tags = item.get('secondary_tags')
                                if isinstance(tags, list):
                                    # Normalize tags to lowercase
                                    clean_tags = [str(t).strip().lower() for t in tags]
                                    df.at[idx, 'Secondary_Tags'] = ", ".join(clean_tags)
                else:
                    print("Could not find JSON in response.")
            except json.JSONDecodeError:
                print("Failed to decode JSON response.")
        
        # Periodic Save
        if (i + 1) * BATCH_SIZE % SAVE_INTERVAL == 0:
            print(f"Saving checkpoint to {output_file}...")
            df.to_excel(output_file, index=False)
            
    # Final Save
    print(f"Final save to {output_file}...")
    df.to_excel(output_file, index=False)
    print(f"Done in {time.time() - start_time:.2f}s")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        target = sys.argv[1]
    else:
        target = DEFAULT_INPUT_FILE
        print(f"No input file specified. Using default: {DEFAULT_INPUT_FILE}")
    
    main(target)
