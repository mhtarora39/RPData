from Bio import Entrez, Medline
import pandas as pd
import multiprocessing as mp
import re
import time
from tqdm import tqdm

# ==============================
# CONFIG
# ==============================
Entrez.email = "your_email@example.com"
N_WORKERS = 4
BATCH_SIZE = 200

QUERY = """
(
  "Photobiomodulation"[MeSH Terms] OR
  "Laser Therapy, Low-Level"[MeSH Terms] OR
  "Low-Level Light Therapy"[MeSH Terms] OR
  "Phototherapy"[MeSH Terms] OR
  photobiomodulation[Title/Abstract] OR
  "red light therapy"[Title/Abstract] OR
  "low level light therapy"[Title/Abstract] OR
  "low-level light therapy"[Title/Abstract] OR
  "low level laser therapy"[Title/Abstract] OR
  "low-level laser therapy"[Title/Abstract] OR
  LLLT[Title/Abstract] OR
  "laser phototherapy"[Title/Abstract]
)
AND
(
  "Visible Light"[MeSH Terms] OR
  "Infrared Rays"[MeSH Terms] OR
  "Light-Emitting Diodes"[MeSH Terms] OR
  "red light"[Title/Abstract] OR
  "visible light"[Title/Abstract] OR
  "near infrared"[Title/Abstract] OR
  LED[Title/Abstract]
)
"""

# ==============================
# NLP HELPERS (HEURISTIC)
# ==============================

def extract_wavelength(text):
    match = re.findall(r'(\d{3,4})\s?nm', text.lower())
    return ", ".join(match) if match else ""

def extract_sample_size(text):
    match = re.findall(r'n\s?=\s?(\d+)', text.lower())
    return ", ".join(match) if match else ""

def detect_study_type(pub_types):
    if not pub_types:
        return ""
    if "Randomized Controlled Trial" in pub_types:
        return "RCT"
    if "Clinical Trial" in pub_types:
        return "Clinical Trial"
    if "Review" in pub_types:
        return "Review"
    return "; ".join(pub_types)

def evidence_tier(study_type):
    if study_type == "RCT":
        return "Tier 1"
    if study_type == "Clinical Trial":
        return "Tier 2"
    if study_type == "Review":
        return "Tier 3"
    return ""

# ==============================
# FETCH FUNCTION (PARALLEL)
# ==============================

def fetch_batch(pmids):
    records = []
    handle = Entrez.efetch(
        db="pubmed",
        id=pmids,
        rettype="medline",
        retmode="text"
    )
    parsed = Medline.parse(handle)
    for r in parsed:
        abstract = r.get("AB", "")
        title = r.get("TI", "")

        study_type = detect_study_type(r.get("PT", []))

        records.append({
            "Title": title,
            "Abstract": abstract,
            "Source": "PubMed",
            "Year": r.get("DP", "")[:4],
            "Journal": r.get("JT", ""),
            "Authors": "; ".join(r.get("AU", [])),
            "Condition/Treatment": "; ".join(r.get("MH", [])),
            "Study Type": study_type,
            "Evidence Tier": evidence_tier(study_type),
            "Sample Size": extract_sample_size(abstract),
            "λ (nm)": extract_wavelength(abstract),
            "Sessions/Frequency": "",  # ❌ requires full text
            "Duration": "",
            "Distance from the device": "",
            "Typical minimum study duration": "",
            "Low level Condition/Symptoms": "",
            "Localized vs Large Area": "",
            "Results": r.get("AB", "")[:500],
            "Full Text link": f"https://pubmed.ncbi.nlm.nih.gov/{r.get('PMID','')}/",
            "Full Text Available": "Yes" if "PMC" in r else "Unknown",
            "Link Text Link": "PubMed",
            "Link (PubMed)": f"https://pubmed.ncbi.nlm.nih.gov/{r.get('PMID','')}/",
            "MeshTerms": "; ".join(r.get("MH", []))
        })
    handle.close()
    return records

# ==============================
# MAIN PIPELINE
# ==============================

def main():
    # Search
    h = Entrez.esearch(db="pubmed", term=QUERY, retmax=10000)
    res = Entrez.read(h)
    h.close()
    pmids = res["IdList"]

    print(f"Retrieved {len(pmids)} PMIDs")

    # Chunk PMIDs
    batches = [pmids[i:i+BATCH_SIZE] for i in range(0, len(pmids), BATCH_SIZE)]

    # Parallel fetch
    pool = mp.Pool(N_WORKERS)
    all_records = []

    for result in tqdm(pool.imap_unordered(fetch_batch, batches), total=len(batches)):
        all_records.extend(result)

    pool.close()
    pool.join()

    df = pd.DataFrame(all_records)
    df.to_csv("photobiomodulation_pubmed_full_dataset.csv", index=False)

    print("Saved: photobiomodulation_pubmed_full_dataset.csv")

if __name__ == "__main__":
    main()
