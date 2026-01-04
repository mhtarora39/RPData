import pandas as pd
import os
import sys
import sys
# import matplotlib.pyplot as plt

INPUT_FILE = 'pubmed_annotated_final_preview_1000.xlsx'

def analyze_annotated_file(file_path):
    if not os.path.exists(file_path):
        print(f"File {file_path} not found.")
        return

    print(f"Loading {file_path}...")
    try:
        df = pd.read_excel(file_path)
    except Exception as e:
        print(f"Error reading Excel file: {e}")
        return

    print(f"\nTotal Records: {len(df)}")
    print("-" * 30)

    # 1. Category Distribution
    if 'Predicted_Category' in df.columns:
        print("\nTOP 10 CATEGORIES:")
        print(df['Predicted_Category'].value_counts().head(10).to_string())
        
        # Calculate percentage
        category_counts = df['Predicted_Category'].value_counts(normalize=True) * 100
        print("\nCATEGORY DISTRIBUTION (%):")
        print(category_counts.head(10).to_string())
    else:
        print("\n'Predicted_Category' column missing.")

    # 2. Top Conditions
    if 'Predicted_Condition' in df.columns:
        print("\nTOP 20 CONDITIONS:")
        print(df['Predicted_Condition'].value_counts().head(20).to_string())
    else:
        print("\n'Predicted_Condition' column missing.")

    # 3. Condition Type Distribution
    if 'Condition_Type' in df.columns:
        print("\nCONDITION TYPES:")
        print(df['Condition_Type'].value_counts().to_string())
    else:
        print("\n'Condition_Type' column missing.")

    # 4. Secondary Tags Analysis
    if 'Secondary_Tags' in df.columns:
        print("\nTOP SECONDARY TAGS:")
        # Split tags by comma, explode to separate rows, trim whitespace, and count
        all_tags = df['Secondary_Tags'].dropna().astype(str).str.split(',').explode().str.strip()
        print(all_tags.value_counts().head(20).to_string())
    else:
        print("\n'Secondary_Tags' column missing.")

if __name__ == "__main__":
    target = INPUT_FILE
    if len(sys.argv) > 1:
        target = sys.argv[1]
    
    analyze_annotated_file(target)
