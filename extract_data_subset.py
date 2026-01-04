import pandas as pd
import os
import sys

INPUT_FILE = 'pubmed_annotated_final_preview_2377_cleaned.xlsx'

def extract_subset(field, value, output_filename=None):
    if not os.path.exists(INPUT_FILE):
        print(f"Error: {INPUT_FILE} not found.")
        return

    print(f"Loading {INPUT_FILE}...")
    try:
        df = pd.read_excel(INPUT_FILE)
    except Exception as e:
        print(f"Error reading file: {e}")
        return

    # Normalize input value for comparison
    value_lower = value.lower()
    
    print(f"Filtering for {field} containing '{value}'...")

    if field == 'category':
        # Exact match or substring for Category
        mask = df['Predicted_Category'].fillna('').astype(str).str.lower().str.contains(value_lower)
    elif field == 'condition':
        # exact match or substring for Condition
        mask = df['Predicted_Condition'].fillna('').astype(str).str.lower().str.contains(value_lower)
    elif field == 'tag':
        # substring for Tag
        mask = df['Secondary_Tags'].fillna('').astype(str).str.lower().str.contains(value_lower)
    elif field == 'type':
        # exact match for Condition Type
        mask = df['Condition_Type'].fillna('').astype(str).str.lower() == value_lower
    else:
        print(f"Unknown field '{field}'. Use: category, condition, tag, type")
        return

    # Apply filter
    subset = df[mask]
    
    count = len(subset)
    print(f"Found {count} matching records.")

    if count > 0:
        if not output_filename:
            # Generate safe filename
            safe_val = "".join(c for c in value if c.isalnum() or c in (' ', '_', '-')).strip().replace(' ', '_')
            output_filename = f"extract_{field}_{safe_val}.xlsx"
        
        subset.to_excel(output_filename, index=False)
        print(f"Saved subset to: {output_filename}")
        
        # Show quick preview
        cols = ['Predicted_Condition', 'Predicted_Category', 'Secondary_Tags']
        print("\nPreview:")
        print(subset[cols].head(5).to_string())
    else:
        print("No matches found.")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python extract_data_subset.py <field> <value> [output_file]")
        print("Fields: category, condition, tag, type")
        print("Example: python extract_data_subset.py condition psoriasis")
        print("Example: python extract_data_subset.py category skin")
    else:
        field = sys.argv[1]
        value = sys.argv[2]
        outfile = sys.argv[3] if len(sys.argv) > 3 else None
        
        extract_subset(field, value, outfile)
