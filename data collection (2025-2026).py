import time
import requests
import pandas as pd
import os

# Manually enter the IFSC Event IDs you want to scrape
EVENT_IDS = [1524, 1478, 1479, 1480, 1482, 1488,
             1405, 1408, 1409, 1410, 1411, 1412] # World Climbing Series 2025-2026

# Number of boulders to extract per round (change to 5 if you want all Qualification boulders)
NUM_BOULDERS = 5

BASE_URL = "https://ifsc.results.info/api/v1"

# Create a persistent session to store cookies automatically
session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://ifsc.results.info/",
    "Origin": "https://ifsc.results.info"
})

# Initialize session by visiting the main page to obtain the required session cookie
print("Initializing session with IFSC server...")
init_resp = session.get("https://ifsc.results.info/")
if init_resp.status_code != 200:
    print(f"Warning: Main page returned status {init_resp.status_code}")

all_rows = []

for event_id in EVENT_IDS:
    print(f"Fetching event {event_id}...")
    event_url = f"{BASE_URL}/events/{event_id}"
    event_resp = session.get(event_url)
    
    if event_resp.status_code != 200:
        print(f"Failed to fetch event {event_id} (Status: {event_resp.status_code})")
        continue
        
    event_data = event_resp.json()
    
    # Extract event-level metadata
    event_name = event_data.get("name", "")
    event_date = event_data.get("starts_at", "")[:10]  # Format: YYYY-MM-DD
    event_location = event_data.get("location", "")
    
    # Iterate through discipline categories (e.g., Men's Boulder, Women's Boulder)
    for d_cat in event_data.get("d_cats", []):
        cat_name = d_cat.get("dcat_name", "").lower()
        
        # Filter for Boulder discipline only
        if "boulder" not in cat_name:
            continue
            
        # Determine gender (check 'women' first since 'men' is a substring of 'women')
        if "women" in cat_name:
            gender = "F"
        elif "men" in cat_name:
            gender = "M"
        else:
            gender = "Unknown"
            
        # Iterate through all rounds in this category (Qualification, Semi-final, Final)
        for c_round in d_cat.get("category_rounds", []):
            round_id = c_round.get("category_round_id")
            round_name = c_round.get("name", "")
            
            results_url = f"{BASE_URL}/category_rounds/{round_id}/results"
            results_resp = session.get(results_url)
            
            if results_resp.status_code != 200:
                print(f"Failed to fetch round {round_id} ({round_name}) - Status: {results_resp.status_code}")
                continue
                
            results_data = results_resp.json()
            
            # Extract athlete-level results
            for athlete in results_data.get("ranking", []):
                row = {
                    "Athlete Name": athlete.get("name", ""),
                    "Gender": gender,
                    "Event Date": event_date,
                    "Event Type": event_name,
                    "Location": event_location,
                    "Round": round_name,
                    "Total Score": athlete.get("score", "")
                }
                
                # Extract zone and top attempts for Boulders 1 to NUM_BOULDERS
                ascents = athlete.get("ascents", [])
                for i in range(NUM_BOULDERS):
                    boulder_num = i + 1
                    if i < len(ascents):
                        ascent = ascents[i]
                        row[f"B{boulder_num}_Zone"] = ascent.get("zone", False)        
                        row[f"B{boulder_num}_Zone_Tries"] = ascent.get("zone_tries", 0)
                        row[f"B{boulder_num}_Top"] = ascent.get("top", False)          
                        row[f"B{boulder_num}_Top_Tries"] = ascent.get("top_tries", 0)
                    else:
                        row[f"B{boulder_num}_Zone"] = None                             
                        row[f"B{boulder_num}_Zone_Tries"] = None
                        row[f"B{boulder_num}_Top"] = None                              
                        row[f"B{boulder_num}_Top_Tries"] = None
                        
                all_rows.append(row)
                
            # Short delay to avoid overloading the IFSC API
            time.sleep(0.5)

# Convert collected data to a DataFrame and export to CSV
if all_rows:
    df = pd.DataFrame(all_rows)
    output_filename = "World_Climbing_2025_2026_dataset.csv"
    # Save the CSV in the exact same folder as this Python script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(script_dir, output_filename)
    df.to_csv(output_path, index=False, encoding="utf-8-sig")
    print(f"Done! Exported {len(df)} rows to {output_filename}")
else:
    print("No data was collected. Please check the Event IDs or session headers.")