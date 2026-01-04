import pandas as pd
import os
import sys
import re

def clean_annotated_file(input_file):
    if not os.path.exists(input_file):
        print(f"Error: File {input_file} not found.")
        return

    print(f"Loading {input_file}...")
    try:
        df = pd.read_excel(input_file)
    except Exception as e:
        print(f"Error reading file: {e}")
        return

    initial_len = len(df)
    print(f"Initial Rows: {initial_len}")

    # --- 1. Clean Category API Leakage (e.g., '9 Circulation...') ---
    if 'Predicted_Category' in df.columns:
        def clean_category(val):
            if pd.isna(val): return val
            # Remove leading digits and whitespace/period (e.g. "9. Circulation" -> "Circulation")
            return re.sub(r'^\d+[\.\s]+', '', str(val))
        
        df['Predicted_Category'] = df['Predicted_Category'].apply(clean_category)

    # --- 2. Normalize and Filter Conditions ---
    if 'Predicted_Condition' in df.columns:
        # Normalize: Title Case, strip
        df['Predicted_Condition'] = df['Predicted_Condition'].astype(str).str.strip().str.title()
        
        # Identify invalid values
        invalid_mask = df['Predicted_Condition'].isin(['Nan', 'None', '', 'Rejected', 'N/A'])
        
        # Option A: Replace with NaN
        # df.loc[invalid_mask, 'Predicted_Condition'] = None
        
        # Option B: Remove these rows entirely (User asked to "clean minor issues", often means remove bad data)
        # Uncomment the next line if you want to DROP rows with no valid condition
        # df = df[~invalid_mask]
        
        # For now, just marking them as NaN so they don't show up as "Nan" string
        df.loc[invalid_mask, 'Predicted_Condition'] = None

    # --- 3. Normalize Secondary Tags ---
    if 'Secondary_Tags' in df.columns:
        def clean_tags(val):
            if pd.isna(val) or val == 'nan': return None
            # Split, lower, strip lines
            tags = [t.strip().lower() for t in str(val).split(',')]
            # Sort for consistency
            tags = sorted(list(set(tags))) # Remove duplicates
            return ", ".join(tags)
            
        df['Secondary_Tags'] = df['Secondary_Tags'].apply(clean_tags)

    # --- Save Output ---
    base, ext = os.path.splitext(input_file)
    output_file = f"{base}_cleaned.xlsx"
    
    # Check if we dropped rows
    dropped = initial_len - len(df)
    if dropped > 0:
        print(f"Dropped {dropped} rows due to cleaning rules.")
    
    print(f"Saving cleaned dataset to {output_file}...")
    df.to_excel(output_file, index=False)
    print("Done!")

    # --- Analysis Report ---
    print("\n" + "="*50)
    print("CLEANED DATA ANALYSIS REPORT")
    print("="*50)

    # 1. Category Distribution
    if 'Predicted_Category' in df.columns:
        print("\nTOP CATEGORIES:")
        counts = df['Predicted_Category'].value_counts()
        percents = df['Predicted_Category'].value_counts(normalize=True) * 100
        stats = pd.DataFrame({'Count': counts, 'Percent': percents})
        print(stats.to_string())

    # 2. Top Conditions
    if 'Predicted_Condition' in df.columns:
        print("\nTOP 25 CONDITIONS:")
        # Filter out Nulls before counting
        cond_series = df['Predicted_Condition'].dropna()
        print(cond_series.value_counts().head(25).to_string())

    # 3. Condition Types
    if 'Condition_Type' in df.columns:
        print("\nCONDITION TYPES:")
        print(df['Condition_Type'].value_counts().to_string())

    # 4. Top Tags
    if 'Secondary_Tags' in df.columns:
        print("\nTOP SECONDARY TAGS:")
        all_tags = df['Secondary_Tags'].dropna().str.split(', ').explode()
        print(all_tags.value_counts().head(20).to_string())

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python clean_annotated.py <input_xlsx_file>")
    else:
        clean_annotated_file(sys.argv[1])
