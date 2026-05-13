import requests
from ddgs import DDGS

def get_datasheet(mpn, manufacturer):
    query = f"{mpn} {manufacturer} datasheet filetype:pdf"
    with DDGS() as ddgs:
        results = [r for r in ddgs.text(query, max_results=5)]
        
    for res in results:
        print(res['href'])

if __name__ == "__main__":
    get_datasheet("NE555", "Texas Instruments")
