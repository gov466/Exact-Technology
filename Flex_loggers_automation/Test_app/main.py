# File: main.py
import os
import csv
import pandas as pd
import time
from selenium.webdriver.support.ui import WebDriverWait
import config
from browser_actions import setup_driver, login_to_portal
from device_processor import process_serial

def main():
    """Main function to run the automation."""
    driver = setup_driver()
    wait = WebDriverWait(driver, 20) 
    
    login_to_portal(driver)
    
    if not os.path.exists('serial_numbers.csv'):
        print("❌ serial_numbers.csv not found. Please create it.")
        driver.quit()
        return

    serials_to_process = []
    with open('serial_numbers.csv', 'r', encoding='utf-8-sig') as csvfile:
        reader = csv.reader(csvfile)
        serials_to_process = [row[0] for row in reader if row]
    
    print(f"✅ Found {len(serials_to_process)} serial numbers to process.")
    
    all_results = [process_serial(driver, wait, serial) for serial in serials_to_process if serial]

    if all_results:
        output_filename = "flex_logger_results.csv"
        try:
            old_df = pd.read_csv(output_filename)
        except FileNotFoundError:
            old_df = pd.DataFrame()
            
        new_df = pd.DataFrame(all_results)
        
        if not old_df.empty: old_df['serial'] = old_df['serial'].astype(str)
        if not new_df.empty: new_df['serial'] = new_df['serial'].astype(str)

        combined_df = pd.concat([old_df, new_df], ignore_index=True)
        combined_df.drop_duplicates(subset=['serial'], keep='last', inplace=True)

        if 'Date' in combined_df.columns:
            cols = list(combined_df.columns)
            cols.insert(0, cols.pop(cols.index('Date')))
            combined_df = combined_df[cols]
        
        # --- NEW: Remove the temporary '_ok' columns before saving ---
        columns_to_drop = ['device_id_ok', 'water_damage_ok', 'cal_successful_ok', 'self_test_ok']
        combined_df.drop(columns=columns_to_drop, inplace=True, errors='ignore')
        
        combined_df.to_csv(output_filename, index=False)
        
        print(f"\n📊 Results have been updated in {output_filename}")
        print("\n--- Final Results Summary ---")
        print(combined_df)
        
    else:
        print("\nNo new results were generated to save.")
        
    input("\nPress Enter to close the browser...")
    driver.quit()

if __name__ == "__main__":
    main()