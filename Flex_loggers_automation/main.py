# File: main.py
import os
import csv
import pandas as pd
import time
from selenium.webdriver.support.ui import WebDriverWait

# Import our custom functions and config variables
import config
from browser_actions import setup_driver, login_to_portal
from device_processor import process_serial

def main():
    """Main function to run the automation."""
    # --- 1. Setup ---
    driver = setup_driver()
    wait = WebDriverWait(driver, 10)
    
    # --- 2. Login ---
    login_to_portal(driver)
    
    # --- 3. Read Serial Numbers ---
    if not os.path.exists(config.INPUT_CSV_PATH):
        print(f"❌ CSV file not found at: {config.INPUT_CSV_PATH}. Please create it.")
        driver.quit()
        return

    serials_to_process = []
    with open(config.INPUT_CSV_PATH, 'r', encoding='utf-8-sig') as csvfile:
        reader = csv.reader(csvfile)
        for row in reader:
            if row: # Ensure the row is not empty
                serials_to_process.append(row[0])
    
    print(f"✅ Found {len(serials_to_process)} serial numbers to process.")
    
    # --- 4. Process Each Serial and Collect Results ---
    all_results = []
    for serial_number in serials_to_process:
        result = process_serial(driver, wait, serial_number)
        if result:
            all_results.append(result)

    # --- 5. Read, Combine, and Save Results ---
    if all_results:
        output_filename = "flex_logger_results.csv"
        
        try:
            old_df = pd.read_csv(output_filename)
        except FileNotFoundError:
            old_df = pd.DataFrame()
            
        new_df = pd.DataFrame(all_results)
        
        # --- NEW: Enforce string type on 'serial' column for both DataFrames ---
        if not old_df.empty:
            old_df['serial'] = old_df['serial'].astype(str)
        if not new_df.empty:
            new_df['serial'] = new_df['serial'].astype(str)

        combined_df = pd.concat([old_df, new_df], ignore_index=True)
        
        combined_df.drop_duplicates(subset=['serial'], keep='last', inplace=True)
        
        combined_df.to_csv(output_filename, index=False)
        
        print(f"\n📊 Results have been updated in {output_filename}")

        # Print the final results table to the command prompt
        print("\n--- Final Results Summary ---")
        print(combined_df)
        
    else:
        print("\nNo new results were generated to save.")
        
    input("\nPress Enter to close the browser...")
    driver.quit()

# This makes the script runnable
if __name__ == "__main__":
    main()