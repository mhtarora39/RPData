import pandas as pd
import os
import sys

DEFAULT_INPUT_FILE = 'pubmed_rlt_layered_20260102_111229.csv'
# OUTPUT_FILE = 'pubmed_filtered_combined.xlsx' # Removed hardcoded output

# List of normalized LLLT terms
LLLT_TERMS = set([
    term.strip('"').lower() for term in [
    '"Light Therapies, Low-Level"', '"Light Therapy, Low-Level"', '"Low-Level Light Therapies"',
    '"Low Level Light Therapy"', '"Therapies, Low-Level Light"', '"Therapy, Low-Level Light"',
    '"LLLT"', '"Photobiomodulation Therapy"', '"Photobiomodulation Therapies"',
    '"Therapies, Photobiomodulation"', '"Therapy, Photobiomodulation"', '"Photobiomodulation"',
    '"Photobiomodulations"', '"Laser Therapy, Low-Level"', '"Laser Therapies, Low-Level"',
    '"Laser Therapy, Low Level"', '"Low-Level Laser Therapies"', '"Laser Biostimulation"',
    '"Biostimulation, Laser"', '"Laser Irradiation, Low-Power"', '"Irradiation, Low-Power Laser"',
    '"Laser Irradiation, Low Power"', '"Laser Phototherapy"', '"Phototherapy, Laser"',
    '"Laser Therapy, Low-Power"', '"Laser Therapies, Low-Power"', '"Laser Therapy, Low Power"',
    '"Low-Power Laser Therapies"', '"Low-Level Laser Therapy"', '"Low Level Laser Therapy"',
    '"Low-Power Laser Irradiation"', '"Low Power Laser Irradiation"', '"Low-Power Laser Therapy"',
    '"Low Power Laser Therapy"', '"Red Light Therapy"', 
    '"cold laser therapy"', '"soft laser therapy"', '"low energy laser therapy"',
    '"low-energy laser therapy"', '"low-intensity laser therapy"', '"monochromatic infrared energy therapy"',
    '"MIRE therapy"', '"light-emitting diode therapy"', '"LED therapy"', '"LEDT"',
    '"near infrared light therapy"', '"near-infrared light therapy"',
    '"near infrared phototherapy"', '"infrared therapy"', '"infrared laser therapy"',
    '"transcranial photobiomodulation"', '"transcranial near-infrared laser therapy"', '"NILT"',
    '"photodynamic therapy"', '"PDT"', '"biostimulation"', '"photo-biotherapy"',
    '"photonic stimulation"', '"therapeutic laser"', '"phototherapy"', '"electromagnetic radiation therapy"'
    ]
])

def filter_pubmed_data(input_file):
    if not os.path.exists(input_file):
        print(f"Error: {input_file} not found.")
        return

    print(f"Loading {input_file}...")
    try:
        if input_file.lower().endswith('.xlsx') or input_file.lower().endswith('.xls'):
            df = pd.read_excel(input_file)
        else:
            # Default to CSV
            df = pd.read_csv(input_file)
    except Exception as e:
        print(f"Error reading file: {e}")
        return

    initial_count = len(df)
    print(f"Initial Rows: {initial_count}")

    # --- Step 1: Filter for Human Studies ---
    # Assuming 'Study Type' == 'Human' based on previous context.
    print("Filtering for 'Human' studies...")
    if 'Study Type' in df.columns:
         df = df[df['Study Type'].str.contains("Human")]
    print(f"Rows after Human filter: {len(df)}")

    # --- Step 2: Ensure Abstract is not Null ---
    print("Filtering rows with non-null Abstracts...")
    df = df.dropna(subset=['Abstract'])
    print(f"Rows after Abstract filter: {len(df)}")

    # --- Step 3: Link (Full Text) contains 'ncbi' ---
    print("Filtering for NCBI links in 'Link (Full Text)'...")
    if 'Link (Full Text)' in df.columns:
        #Ensure column is string to avoid errors on non-string types
        df = df[df['Link (Full Text)'].astype(str).str.contains('ncbi', case=False, na=False)]
    print(f"Rows after NCBI link filter: {len(df)}")

    # --- Step 4: Filter based on LLLT MeSH Terms ---
    print("Filtering based on LLLT MeSH Terms...")
    if 'MeSH Terms' in df.columns:
        def has_lllt_term(mesh_text):
            if pd.isna(mesh_text):
                return False
            text_lower = str(mesh_text).lower()
            for term in LLLT_TERMS:
                if term in text_lower:
                    return True
            return False
    
        df = df[df['MeSH Terms'].apply(has_lllt_term) | df['Abstract'].apply(has_lllt_term)]
    print(f"Rows after MeSH Terms filter: {len(df)}")

    # --- Generate Output Filename ---
    base, ext = os.path.splitext(input_file)
    output_file = f"{base}_filtered_combined.xlsx"

    # --- Final Save ---
    print(f"Saving final dataset to {output_file}...")
    try:
        df.to_excel(output_file, index=False)
        print("Done!")
    except Exception as e:
        print(f"Error saving to Excel: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        target_file = sys.argv[1]
    else:
        target_file = DEFAULT_INPUT_FILE
        print(f"No input file specified. Using default: {DEFAULT_INPUT_FILE}")
        
    filter_pubmed_data(target_file)
