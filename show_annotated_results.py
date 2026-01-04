import pandas as pd
import os
import sys

def show_results(input_file, count=100):
    if not os.path.exists(input_file):
        print(f"File {input_file} not found.")
        return

    print(f"Loading {input_file}...")
    try:
        if input_file.lower().endswith('.csv'):
            df = pd.read_csv(input_file)
        else:
            df = pd.read_excel(input_file)
    except Exception as e:
        print(f"Error reading file: {e}")
        return
    
    # Select columns
    cols = ['Abstract', 'Predicted_Condition', 'Predicted_Category', 'Condition_Type', 'Secondary_Tags']
    # Check if they exist
    existing_cols = [c for c in cols if c in df.columns]
    
    # Filter for rows that actually have predictions
    if 'Predicted_Condition' in df.columns:
        df_predicted = df.dropna(subset=['Predicted_Condition'])
        print(f"Rows with predictions: {len(df_predicted)}")
    else:
        print("Warning: 'Predicted_Condition' column not found.")
    
    print(f"\nTotal rows in file: {len(df)}")
    
    print(f"\n--- First {count} Rows (or available) with Predictions ---")
    # Show first N rows
    subset = df.head(count) 
    
    # Print a preview to console
    print(subset[existing_cols].head(20).to_string())
    
    # Generate output filename
    base, ext = os.path.splitext(input_file)
    output_preview = f"{base}_preview_{count}.xlsx"

    subset[existing_cols].to_excel(output_preview, index=False)
    print(f"\nSaved these columns for the first {count} rows to: {output_preview}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python show_annotated_results.py <input_file> [count]")
        sys.exit(1)
        
    target_file = sys.argv[1]
    row_count = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    
    show_results(target_file, row_count)
