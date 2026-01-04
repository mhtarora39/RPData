import pandas as pd
import requests
import json
import time

# Configuration
INPUT_FILE = 'test.xlsx'
OUTPUT_FILE = 'output_processed.xlsx'
COLUMN_NAME = 'Question'
MODEL_NAME = 'gpt-oss:20b'
OLLAMA_API_URL = "http://localhost:11434/api/generate"

def query_ollama(prompt, model=MODEL_NAME):
    """
    Sends a prompt to the local Ollama instance and returns the response.
    """
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }
    
    try:
        response = requests.post(OLLAMA_API_URL, json=payload)
        response.raise_for_status()
        return response.json().get('response', '')
    except requests.exceptions.RequestException as e:
        print(f"Error querying Ollama: {e}")
        return f"Error: {e}"

def main():
    print(f"Loading {INPUT_FILE}...")
    try:
        df = pd.read_excel(INPUT_FILE)
    except FileNotFoundError:
        print(f"Error: {INPUT_FILE} not found. Please create it or provide an existing file.")
        return

    if COLUMN_NAME not in df.columns:
        print(f"Error: Column '{COLUMN_NAME}' not found in {INPUT_FILE}.")
        print(f"Available columns: {list(df.columns)}")
        return

    print(f"Processing {len(df)} rows using model '{MODEL_NAME}'...")
    
    # Create lists to store responses to avoid memory fragmentation with DataFrame concatenation in loop
    responses = []
    
    for index, row in df.iterrows():
        question = str(row[COLUMN_NAME])
        print(f"\nRow {index + 1}/{len(df)}: {question}")
        
        start_time = time.time()
        answer = query_ollama(question)
        duration = time.time() - start_time
        
        print(f"Response ({duration:.2f}s): {answer[:100]}...")
        responses.append(answer)

    df['Model_Response'] = responses
    
    print(f"\nSaving results to {OUTPUT_FILE}...")
    df.to_excel(OUTPUT_FILE, index=False)
    print("Done!")

if __name__ == "__main__":
    main()
