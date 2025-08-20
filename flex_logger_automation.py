from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from datetime import datetime, timedelta
from selenium.common.exceptions import NoSuchElementException

import csv
import time
import os
import pandas as pd

# Set up Edge
driver = webdriver.Edge()

wait = WebDriverWait(driver, 10)

# Open login page
driver.get("https://portal.exacttechnology.com/")

time.sleep(2)  # Wait for page to load

# Locate email field and type
driver.find_element(By.NAME, "email").send_keys("govind.raj@exacttechnology.com")

# Locate password field and type
driver.find_element(By.NAME, "password").send_keys("Exact@2125")

# Press Enter or click the login button
driver.find_element(By.NAME, "password").send_keys(Keys.RETURN)

time.sleep(5)  # Wait to see the result

serials = []

script_dir = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(script_dir, "serial_numbers.csv")

if not os.path.exists(csv_path):
    print(f"CSV not found at: {csv_path}")
    csv_path = input("Enter full path to your CSV file: ").strip()

# Double-check file exists
if not os.path.exists(csv_path):
    print("❌ File not found. Please check the path and try again.")
    input("Press Enter to exit...")
    exit()

# Now safely open the CSV
with open(csv_path,'r',encoding='utf-8-sig', newline='') as csvfile:
    # process CSV content here
    print("✅ CSV loaded successfully!")
    # Example: reading all rows
    import csv
    reader = csv.reader(csvfile)
    
    for row in reader:
        serials.append(row[0])
        print(row)

results = []

test_time = datetime.now()
for serial in serials:
    driver.get("https://portal.exacttechnology.com/ETCadmin/hardware")  # Replace with your actual search page URL

    # Wait for the serial number input box and enter serial number
    serial_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '#search')))  ## Replace serial_input with actual input field ID

    #print(type(serial_input))
    #print(serial_input)

    serial_input.clear()
    serial_input.send_keys(serial)
    serial_input.send_keys(Keys.RETURN)

     # Wait for the search results and click on the serial link
    serial_link = wait.until(EC.element_to_be_clickable((By.XPATH, f"//a[contains(text(), '{serial}')]")))
    serial_link.click()


    # Wait for results page to load relevant data
    firmware = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '#root > div > main > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(1) > div > div > div:nth-child(7) > div:nth-child(1) > span:nth-child(2)'))).text.strip()

    battery =driver.find_element(By.CSS_SELECTOR, '#root > div > main > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(1) > div > div > div:nth-child(7) > div:nth-child(2) > span.grey').text.strip().replace('%', '').replace('V', '').replace('(','').replace(')','')
    battery_val=float(battery)    

    ambient_temp = float(driver.find_element(By.CSS_SELECTOR,'#root > div > main > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(2) > div > div > div:nth-child(2) > div:nth-child(6) > span:nth-child(2)' ).text.strip()) 
 
    power_mode =  driver.find_element(By.CSS_SELECTOR,'#root > div > main > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(3) > div > div > div:nth-child(2) > div > div:nth-child(2) > div:nth-child(4) > span:nth-child(2)').text.strip() 
    
    battery_val=float(battery)
    
    firmware_ok = (firmware == "1.4.0")
    battery_ok = (battery_val == 100.0 or battery_val > 4.10)
    ambient_temp_ok = (20 < ambient_temp < 25)
    power_mode_ok = (power_mode.lower() == "probe")    

    view_client_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, '#root > div > main > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(1) > div > div > div:nth-child(1) > div > div > div:nth-child(2) > div > div > button > div')))
    view_client_btn.click()
    
    # Step 2: Wait for calibration table/list to appear
    calibrations = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, '#root > div > main > div.hardware-stats > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(4) > div > div > div > div.exact_basicTable > table > tbody > tr:nth-child(1)')))

try:
    # Try to find the "pass" element
        pass_element = driver.find_element(By.CSS_SELECTOR, "#root > div > main > div.hardware-stats > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(4) > div > div > div > div.exact_basicTable > table > tbody > tr:nth-child(1) > td:nth-child(3) > div > div:nth-child(2)")
        print("Calibration already passed. Skipping approval steps.")
except NoSuchElementException:
        print("No calibration pass found. Proceeding with approval steps...")

            # Step 3: Click on the three dots menu for this calibration
        menu_btn = cal.find_element(By.CSS_SELECTOR, '#root > div > main > div.hardware-stats > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(4) > div > div > div > div.exact_basicTable > table > tbody > tr:nth-child(1) > td:nth-child(6) > div > button > span > svg > path')
        menu_btn.click()

            # Step 4: Wait for popup to appear
        popup = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'body > div.MuiPopover-root > div.MuiPaper-root.MuiMenu-paper.MuiPopover-paper.MuiPaper-elevation8.MuiPaper-rounded > ul > li')))
        popup.click()

	    

            # Step 5: Fill in "Calibrated By" and "Approved By"
        calibrated_by_input = popup.find_element(By.CSS_SELECTOR, 'CSS_SELECTOR_CALIBRATED_BY')
        calibrated_by_input.clear()
        calibrated_by_input.send_keys("Person Who Did Calibration")

        approved_by_input = popup.find_element(By.CSS_SELECTOR, 'body > div.MuiDialog-root > div.MuiDialog-container.MuiDialog-scrollPaper > div > div > div:nth-child(4) > div:nth-child(1) > div.MuiFormControl-root.MuiTextField-root.textField.mode-2.MuiFormControl-fullWidth > div')
        approved_by_input.clear()
        approved_by_input.send_keys("Cesar Bello")

            # Step 6: Click "Approve"
        approve_btn = popup.find_element(By.CSS_SELECTOR, 'body > div.MuiDialog-root > div.MuiDialog-container.MuiDialog-scrollPaper > div > div > div:nth-child(4) > div:nth-child(2) > div.MuiFormControl-root.MuiTextField-root.textField.mode-2.MuiFormControl-fullWidth > div')
        approve_btn.click()

        print(f"Calibration approved for serial {serial}")

       # except Exception as e:
            #print(f"Failed to approve calibration for serial {serial}: {e}")
    
    
     # case-insensitive
    
# Final pass/fail
if firmware_ok and battery_ok and ambient_temp_ok and power_mode_ok and calibrations:
   status = "PASS"
else:
   status = "FAIL"


 # Determine pass/fail
   # overall_pass = all([firmware_ok, pass_battery, ambient_temp_ok])


    # Save data for report
results.append({
        'serial': serial,
        'firmware': firmware_ok,
        'battery': battery_ok,
        'calibration': calibrations
    })

results.append({"serial": serial, "firmware": firmware_ok, "battery": battery_ok, "ambient_temp":ambient_temp_ok , "status": "PASS"})



print(f"{serial} | Firmware: {firmware} | battery : {battery}| ambient_temp : {ambient_temp} | Power Mode: {power_mode} | Status: {status}") 
input("Press Enter to close the browser...")
driver.quit()

    #time.sleep(1)  # Optional: wait a bit before next iteration





