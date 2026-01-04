import pandas as pd
import ast

INPUT_FILE = 'human_studies_with_abstracts.xlsx'
OUTPUT_FILE = 'human_studies_lllt_filtered.xlsx'

# List of terms to filter by (normalized to lowercase for case-insensitive matching)
RAW_TERMS = [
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
    # Additional Terms
    '"cold laser therapy"', '"soft laser therapy"', '"low energy laser therapy"',
    '"low-energy laser therapy"', '"low-intensity laser therapy"', '"monochromatic infrared energy therapy"',
    '"MIRE therapy"', '"light-emitting diode therapy"', '"LED therapy"', '"LEDT"',
    '"near infrared light therapy"', '"near-infrared light therapy"',
    '"near infrared phototherapy"', '"infrared therapy"', '"infrared laser therapy"',
    '"transcranial photobiomodulation"', '"transcranial near-infrared laser therapy"', '"NILT"',
    '"photodynamic therapy"', '"PDT"', '"biostimulation"', '"photo-biotherapy"',
    '"photonic stimulation"', '"therapeutic laser"', '"phototherapy"', '"electromagnetic radiation therapy"'
]

# Clean terms: remove extra quotes and lowercase
TARGET_TERMS = set(term.strip('"').lower() for term in RAW_TERMS)

def filter_lllt_studies():
    print(f"Loading {INPUT_FILE}...")
    try:
        df = pd.read_excel(INPUT_FILE)
    except Exception as e:
        print(f"Error loading Excel file: {e}")
        return

    print(f"Total rows before filter: {len(df)}")
    
    # Ensure MeSH Terms column exists and handle NaNs
    if 'MeSH Terms' not in df.columns:
        print("Error: 'MeSH Terms' column not found.")
        return

    # Function to check if any target term is in the MeSH Terms
    def has_target_term(mesh_entry):
        if pd.isna(mesh_entry):
            return False
        
        # The CSV string might be semicolon separated or comma separated, usually semicolon in PubMed data
        # Normalize: convert to lowercase and check for substrings
        # Note: Exact string matching against the list items is safer than partial substring to avoid false positives 
        # (e.g., 'laser' matching 'laser print'), but given the medical context, we will split by delimiters.
        
        entry_lower = str(mesh_entry).lower()
        
        # Check against each potential delimiter format if needed, but simple string containment works for single phrases
        # However, to be strict as requested ("must come from"), we check if any target term exists in the text.
        
        for term in TARGET_TERMS:
            if term in entry_lower:
                return True
        
        return False

    print("Filtering rows based on MeSH Terms...")
    # Apply filter
    mask = df['MeSH Terms'].apply(has_target_term)
    df_filtered = df[mask]

    print(f"Rows matching LLLT/Photobiomodulation terms: {len(df_filtered)}")
    print(f"Removed: {len(df) - len(df_filtered)}")

    print(f"Saving to {OUTPUT_FILE}...")
    df_filtered.to_excel(OUTPUT_FILE, index=False)
    print("Done!")

if __name__ == "__main__":
    filter_lllt_studies()
