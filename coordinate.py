import pandas as pd
import math
import os

def haversine(lat1, lon1, lat2, lon2):
    lon1, lat1, lon2, lat2 = map(math.radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1 
    dlat = lat2 - lat1 
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a)) 
    return 6371 * c

def run_correlation():
    print("=== Coordinate Correlation Tool ===")
    
    # SIMPLE NAMES: Python will look in the same folder as this script
    master_file = 'sangareddy_master_directory.xlsx'
    image_file = 'image_metadata.csv'
    output_file = 'final_results.csv'

    # 1. Verify files are there
    if not os.path.exists(master_file):
        print(f"Error: Could not find '{master_file}' in this folder.")
        print(f"Current folder contents: {os.listdir('.')}")
        return
    if not os.path.exists(image_file):
        print(f"Error: Could not find '{image_file}' in this folder.")
        print(f"Current folder contents: {os.listdir('.')}")
        return

    try:
        print("Files found! Loading data...")
        master_df = pd.read_excel(master_file)
        image_df = pd.read_csv(image_file)

        master_df = master_df.dropna(subset=['latitude', 'longitude'])
        image_df = image_df.dropna(subset=['latitude', 'longitude'])

        print(f"Matching {len(image_df)} images. Please wait...")
        results = []

        for i, img in image_df.iterrows():
            master_df['dist'] = master_df.apply(
                lambda shop: haversine(img['latitude'], img['longitude'], shop['latitude'], shop['longitude']), 
                axis=1
            )
            closest = master_df.nsmallest(1, 'dist').iloc[0]
            results.append({
                'image_name': img['image_name'],
                'image_lat': img['latitude'],
                'image_lon': img['longitude'],
                'shop_name': closest['shop_name'],
                'shop_lat': closest['latitude'],
                'shop_lon': closest['longitude'],
                'dist_meters': round(closest['dist'] * 1000, 2)
            })

        pd.DataFrame(results).to_csv(output_file, index=False)
        print(f"SUCCESS! Created: {output_file}")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    run_correlation()
