import pandas as pd
import sys
import os

# Configuration
CSV_FILE = 'human_studies_with_abstracts.xlsx'

def analyze_csv(file_path):
    """
    Analyzes the given CSV file and prints summary statistics.
    """
    if not os.path.exists(file_path):
        print(f"Error: File '{file_path}' not found.")
        return

    print(f"Loading {file_path}...")
    try:
        df = pd.read_excel(file_path)
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return

    print("\n" + "="*50)
    print(f"DATASET SUMMARY: {file_path}")
    print("="*50)
    
    # Basic info
    total_rows = len(df)
    total_cols = len(df.columns)
    print(f"Total Rows:    {total_rows:,}")
    print(f"Total Columns: {total_cols}")
    print(f"Memory Usage:  {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")

    print("\n" + "-"*50)
    print("MISSING VALUES ANALYSIS")
    print("-"*50)
    missing = df.isnull().sum()
    missing_percent = (df.isnull().sum() / len(df)) * 100
    missing_df = pd.DataFrame({'Missing Count': missing, 'Percentage': missing_percent})
    missing_df = missing_df[missing_df['Missing Count'] > 0].sort_values(by='Percentage', ascending=False)
    
    if missing_df.empty:
        print("No missing values found.")
    else:
        print(missing_df.to_string(formatters={'Percentage': '{:.2f}%'.format}))

    print("\n" + "-"*50)
    print("CATEGORICAL DATA DISTRIBUTION (Top 5)")
    print("-"*50)
    
    categorical_cols = ['Evidence Tier', 'Study Type', 'Year', 'Journal']
    
    for col in categorical_cols:
        if col in df.columns:
            print(f"\n[{col}] Distribution:")
            print(df[col].value_counts(dropna=False).head(5).to_string())
        else:
            print(f"\nColumn '{col}' not found.")

    print("\n" + "-"*50)
    print("NUMERIC STATS (where available)")
    print("-"*50)
    
    # Filter for numeric columns that are actually relevant (excluding Year which is categoricalish)
    numeric_cols = ['Lux', 'Φ (mW)', 'E (W/cm2)', 'Q (J)', 'H (J/cm2)', 'Sessions']
    existing_numeric_cols = [c for c in numeric_cols if c in df.columns]
    
    if existing_numeric_cols:
        print(df[existing_numeric_cols].describe().T)
    else:
        print("No specific numeric metrics found.")

    print("\n" + "="*50)
    print("Analysis Complete")
    print("="*50)

if __name__ == "__main__":
    # Allow passing file path as argument, otherwise use default
    target_file = sys.argv[1] if len(sys.argv) > 1 else CSV_FILE
    analyze_csv(target_file)
