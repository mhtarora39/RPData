import pandas as pd
import os
import sys

# Default input
DEFAULT_INPUT_FILE = 'pubmed_annotated_final_preview_2377_cleaned.xlsx'

def analyze_cleaned_data(file_path):
    if not os.path.exists(file_path):
        print(f"Error: File {file_path} not found.")
        return

    print(f"Loading {file_path}...")
    try:
        df = pd.read_excel(file_path)
    except Exception as e:
        print(f"Error reading file: {e}")
        return

    total_records = len(df)
    print(f"\nTotal Records: {total_records}")
    print("=" * 60)

    # --- 1. Category Analysis ---
    if 'Predicted_Category' in df.columns:
        print("\n[ TOP CATEGORIES ]")
        counts = df['Predicted_Category'].value_counts()
        percents = df['Predicted_Category'].value_counts(normalize=True) * 100
        stats = pd.DataFrame({'Count': counts, 'Percent (%)': percents.round(2)})
        print(stats.to_string())

    # --- 2. Condition Analysis ---
    if 'Predicted_Condition' in df.columns:
        print("\n[ TOP 30 CONDITIONS ]")
        # Ensure we don't count NaNs
        cond_counts = df['Predicted_Condition'].dropna().value_counts()
        cond_percents = (cond_counts / total_records) * 100
        cond_stats = pd.DataFrame({'Count': cond_counts, 'Percent (%)': cond_percents.round(2)})
        print(cond_stats.head(30).to_string())
          
        # Save Top 50 conditions to a CSV for user review
        #top_50_file = "top_50_conditions.csv"
        #cond_stats.head(50).to_csv(top_50_file)
        #print(f"\n-> Saved top 50 conditions to: {top_50_file}")

        #print(set(df['Predicted_Condition'].unique()))
    # --- 3. Condition Type Analysis ---
    if 'Condition_Type' in df.columns:
        print("\n[ CONDITION TYPES ]")
        print(df['Condition_Type'].value_counts().to_string())

    # --- 4. Tag Analysis ---
    if 'Secondary_Tags' in df.columns:
        print("\n[ TOP 20 SECONDARY TAGS ]")
        # Split tags by comma, flatten the list
        all_tags = df['Secondary_Tags'].dropna().astype(str).str.split(', ').explode()
        print(all_tags.value_counts().head(20).to_string())

    # --- 5. Cross-Tabulation: Top Condition per Category ---
    if 'Predicted_Category' in df.columns and 'Predicted_Condition' in df.columns:
        print("\n[ MOST COMMON CONDITION PER CATEGORY ]")
        # Group by Category and find the mode (most frequent) condition
        # We drop NaNs to find the most common *valid* condition
        top_per_cat = df.dropna(subset=['Predicted_Condition']).groupby('Predicted_Category')['Predicted_Condition'].agg(
            lambda x: f"{x.mode().iloc[0]} ({x.value_counts().iloc[0]})" if not x.mode().empty else "N/A"
        )
        print(top_per_cat.to_string())

if __name__ == "__main__":
    target = DEFAULT_INPUT_FILE
    if len(sys.argv) > 1:
        target = sys.argv[1]
    
    analyze_cleaned_data(target)
