import pandas as pd
import os
import sys

INPUT_FILE = 'pubmed_annotated_final_preview_2377.xlsx'

def analyze_data(file_path):
    if not os.path.exists(file_path):
        print(f"File {file_path} not found.")
        return

    print(f"Loading {file_path}...")
    try:
        df = pd.read_excel(file_path)
    except Exception as e:
        print(f"Error reading path: {e}")
        return

    print(f"\nTotal Records: {len(df)}")
    print("-" * 50)

    # --- Pre-processing/Normalization for Analysis ---
    # Since the user reverted the cleaning in the extraction script, we do it here for stats.
    if 'Predicted_Condition' in df.columns:
        # Normalize to Title Case, strip whitespace
        df['Predicted_Condition_Clean'] = df['Predicted_Condition'].astype(str).str.strip().str.title()
    
    if 'Secondary_Tags' in df.columns:
        # Lowercase everything
        df['Secondary_Tags_Clean'] = df['Secondary_Tags'].astype(str).str.lower()

    # 1. Category Distribution
    if 'Predicted_Category' in df.columns:
        print("\nTOP CATEGORIES:")
        counts = df['Predicted_Category'].value_counts()
        percents = df['Predicted_Category'].value_counts(normalize=True) * 100
        
        # Combine into a nice dataframe for printing
        stats = pd.DataFrame({'Count': counts, 'Percent': percents})
        print(stats.to_string())

    # 2. Top Conditions (Cleaned)
    if 'Predicted_Condition_Clean' in df.columns:
        print("\nTOP 25 CONDITIONS (Normalized):")
        # Exclude 'None', 'Nan', 'Rejected' if they exist and aren't relevant
        condition_counts = df['Predicted_Condition_Clean'].value_counts()
        print(condition_counts.head(25).to_string())

    # 3. Condition Type Distribution
    if 'Condition_Type' in df.columns:
        print("\nCONDITION TYPES:")
        print(df['Condition_Type'].value_counts().to_string())

    # 4. Secondary Tags Analysis
    if 'Secondary_Tags_Clean' in df.columns:
        print("\nTOP SECONDARY TAGS:")
        # Split by comma, explode, strip whitespace again
        all_tags = df['Secondary_Tags_Clean'].dropna().str.split(',').explode().str.strip()
        # Remove empty strings
        all_tags = all_tags[all_tags != 'nan']
        all_tags = all_tags[all_tags != '']
        print(all_tags.value_counts().head(25).to_string())

if __name__ == "__main__":
    target = INPUT_FILE
    if len(sys.argv) > 1:
        target = sys.argv[1]
    
    analyze_data(target)
