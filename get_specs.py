import argparse
import csv
import os
import re
import requests
from ddgs import DDGS
from urllib.parse import urlparse

OUTPUT_DIR = "DownloadedSpecs"

def sanitize_filename(filename):
    """Remove invalid characters from a filename."""
    return re.sub(r'[\\/*?:"<>|]', "", filename)

def download_pdf(url, filepath):
    """Download a PDF from a URL and save it to the filepath."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    try:
        response = requests.get(url, headers=headers, stream=True, timeout=15)
        response.raise_for_status()
        
        # Verify it's actually a PDF
        content_type = response.headers.get('Content-Type', '')
        if 'application/pdf' not in content_type.lower() and not url.lower().endswith('.pdf'):
            print(f"  [-] Warning: URL might not be a PDF ({content_type})")
            
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        return True
    except requests.exceptions.RequestException as e:
        print(f"  [-] Error downloading {url}: {e}")
        return False

def get_datasheet(mpn, manufacturer):
    """Search for and download the datasheet for a given MPN and manufacturer."""
    print(f"[*] Searching for {manufacturer} {mpn}...")
    
    # Ensure output directory exists
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        
    filename = sanitize_filename(f"{manufacturer}_{mpn}.pdf".replace(" ", "_"))
    filepath = os.path.join(OUTPUT_DIR, filename)
    
    if os.path.exists(filepath):
        print(f"  [+] Already exists: {filepath}")
        return
        
    query = f"{mpn} {manufacturer} datasheet filetype:pdf"
    
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
            
        if not results:
            print("  [-] No results found.")
            return
            
        for res in results:
            url = res.get('href')
            if url and url.lower().endswith('.pdf'):
                print(f"  [+] Found PDF: {url}")
                print(f"  [*] Downloading...")
                if download_pdf(url, filepath):
                    print(f"  [+] Saved as {filepath}")
                    return
                
        print("  [-] Could not successfully download any valid PDFs from the search results.")
        
    except Exception as e:
        print(f"  [-] Search error: {e}")

def process_csv(csv_path):
    """Read a CSV file and download datasheets for each row."""
    if not os.path.exists(csv_path):
        print(f"[-] CSV file not found: {csv_path}")
        return
        
    with open(csv_path, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        # Check if required columns exist
        headers = [h.lower() for h in reader.fieldnames]
        
        mpn_col = None
        mfr_col = None
        
        # Try to find the appropriate columns
        for col in reader.fieldnames:
            col_lower = col.lower()
            if 'mpn' in col_lower or 'part' in col_lower:
                mpn_col = col
            if 'mfr' in col_lower or 'manufacturer' in col_lower or 'brand' in col_lower:
                mfr_col = col
                
        if not mpn_col or not mfr_col:
            print("[-] Could not automatically determine MPN and Manufacturer columns in CSV.")
            print(f"Available columns: {reader.fieldnames}")
            return
            
        print(f"[*] Using columns: MPN='{mpn_col}', Manufacturer='{mfr_col}'")
        
        for row in reader:
            mpn = row.get(mpn_col, '').strip()
            mfr = row.get(mfr_col, '').strip()
            
            if mpn and mfr:
                get_datasheet(mpn, mfr)

def main():
    parser = argparse.ArgumentParser(description="Download electronic component datasheets.")
    
    # Mutually exclusive group: either provide MPN+MFR or a CSV file
    group = parser.add_mutually_exclusive_group(required=True)
    
    group.add_argument("-c", "--csv", help="Path to CSV file containing components")
    
    # We use another argument for MPN, but since it's mutually exclusive with CSV, we make it optional here
    # and handle the requirement logic manually or with sub-groups.
    group.add_argument("-m", "--mpn", help="Manufacturer Part Number")
    
    parser.add_argument("-f", "--mfr", help="Manufacturer name (required if using -m/--mpn)")
    
    args = parser.parse_args()
    
    if args.mpn:
        if not args.mfr:
            parser.error("-f/--mfr is required when using -m/--mpn")
        get_datasheet(args.mpn, args.mfr)
    elif args.csv:
        process_csv(args.csv)

if __name__ == "__main__":
    main()
