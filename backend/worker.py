import sys
import os
import pandas as pd
import requests
from bs4 import BeautifulSoup
import json
from gdelt import gdelt

LOCK_FILE = 'worker.lock'
REQUEST_HEADER = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'
}

def scrape_real_headline(url):
    """
    Visits a URL and scrapes the content of the <title> tag.
    """
    if not isinstance(url, str) or not url.startswith('http'):
        return "Invalid URL"
    try:
        response = requests.get(url, headers=REQUEST_HEADER, timeout=5)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        headline = soup.find('title').get_text().strip()
        return headline
    except requests.exceptions.RequestException as e:
        print(f"  -> Could not fetch {url}: {e}")
        return "Could not fetch headline"
    except Exception as e:
        print(f"  -> Error parsing {url}: {e}")
        return "Parsing error"

def run_worker():
    """
    Main function wrapped in a try...finally block to ensure the lock is always removed.
    """
    try:
        if len(sys.argv) > 1:
            timespan = sys.argv[1]
        else:
            timespan = '6h'
        
        print(f"WORKER: Starting for timespan: {timespan}...")
        
        print("WORKER: Fetching from GDELT...")
        gd = gdelt(version=2)
        results = gd.Search(timespan, table='events', output='df')
        
        if results is None or results.empty:
            print("WORKER: No data from GDELT. Exiting.")
            return
            
        essential_cols = ['Actor1Geo_Lat', 'Actor1Geo_Long', 'AvgTone', 'GoldsteinScale', 'SOURCEURL']
        if not all(col in results.columns for col in essential_cols):
            print("WORKER: Essential columns missing. Exiting.")
            return

        df = results[essential_cols].copy()
        df.dropna(subset=essential_cols, inplace=True)
        df.drop_duplicates(subset=['SOURCEURL'], keep='first', inplace=True)
        
        df = df.head(50) 
        print(f"WORKER: Found {len(df)} unique events to process.")

        headlines = []
        for index, row in df.iterrows():
            print(f"WORKER: Scraping headline {index + 1} of {len(df)}...")
            url = row['SOURCEURL']
            headline = scrape_real_headline(url)
            headlines.append(headline)
        
        df['real_headline'] = headlines

        df.rename(columns={'Actor1Geo_Lat': 'lat', 'Actor1Geo_Long': 'lon', 'AvgTone': 'sentiment', 'GoldsteinScale': 'magnitude'}, inplace=True)
        df['source'] = df['SOURCEURL'].apply(lambda url: url.split('/')[2])
        df['headline'] = df['real_headline']
        final_df = df[['lat', 'lon', 'headline', 'source', 'sentiment', 'magnitude']]

        output_data = final_df.to_dict(orient='records')
        with open('data.json', 'w') as f:
            json.dump(output_data, f, indent=2)

        print("\nWORKER: Finished successfully!")
        print(f"WORKER: Saved {len(output_data)} events to data.json.")

    finally:
        # This code will always run, ensuring the lock is removed.
        if os.path.exists(LOCK_FILE):
            os.remove(LOCK_FILE)
            print("WORKER: Lock file removed.")

if __name__ == '__main__':
    run_worker()