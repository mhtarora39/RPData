import pandas as pd
import os

INPUT_CSV = 'pubmed_rlt_layered_20260102_111229.csv'
OUTPUT_EXCEL = 'human_studies_with_abstracts.xlsx'

def process_data():
    print(f"Loading {INPUT_CSV}...")
    try:
        df = pd.read_csv(INPUT_CSV)
    except Exception as e:
        print(f"Error loading CSV: {e}")
        return

    initial_count = len(df)
    print(f"Total rows: {initial_count}")

    # 1. Filter for Human studies
    # Interpreting "human trails" as 'Study Type' == 'Human'. 
    # Note: If stricter filtering for 'Clinical Trial'/'RCT' is needed, we can adjust.
    print("Filtering for 'Study Type' == 'Human'...")
    df_human = df[df['Study Type'] == 'Human'].copy()
    human_count = len(df_human)
    print(f"Rows after 'Human' filter: {human_count} (Removed {initial_count - human_count})")

    # 2. Remove rows where Abstract is missing
    print("Removing rows with missing 'Abstract'...")
    df_clean = df_human.dropna(subset=['Abstract'])
    final_count = len(df_clean)
    print(f"Rows after dropping missing abstracts: {final_count} (Removed {human_count - final_count})")

    # Save to Excel
    print(f"Saving to {OUTPUT_EXCEL}...")
    try:
        # Using openpyxl engine for xlsx
        df_clean.to_excel(OUTPUT_EXCEL, index=False, engine='openpyxl')
        print("Done!")
    except Exception as e:
        print(f"Error saving to Excel: {e}")

if __name__ == "__main__":
    process_data()
