# File: device_processor.py
import time
from datetime import datetime
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import config
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def scrape_production_data(driver, wait, serial):
    """Navigates to the production app and scrapes all specified details using their XPaths."""
    print("  -> Navigating to Flex Production App...")
    production_data = {}
    try:
        driver.get(config.PRODUCTION_APP_URL)
        time.sleep(5)

        # --- FINAL FIX: Using the stable 'title' attribute to find the correct icon ---
        left_search_icon_xpath = "//div[@title='Check Device']"
        print("  -> DEBUG: Clicking the 'Check Device' view icon...")
        wait.until(EC.element_to_be_clickable((By.XPATH, left_search_icon_xpath))).click()
        time.sleep(2) # Allow time for the main view to load/reset

        # Now, find the main search bar
        search_bar_xpath = '//*[@id="ReactRoot"]/div/header/div/div[2]/form/input'
        print("  -> DEBUG: Waiting for main search bar...")
        search_bar = wait.until(EC.element_to_be_clickable((By.XPATH, search_bar_xpath)))
        
        # Aggressively clear and enter the serial number
        search_bar.click()
        time.sleep(0.5)
        search_bar.send_keys(Keys.CONTROL, 'a')
        search_bar.send_keys(Keys.BACKSPACE)
        time.sleep(0.5)
        
        print(f"  -> DEBUG: Slowly typing serial: {serial}...")
        for char in serial:
            search_bar.send_keys(char)
            time.sleep(0.1)
        
        search_bar.send_keys(Keys.RETURN)
        
        # Wait for the first piece of data to appear to confirm results are loaded
        rework_order_xpath = '//*[@id="scroller"]/div/div/section/div[1]/div[2]/div[1]/div/span'
        wait.until(EC.presence_of_element_located((By.XPATH, rework_order_xpath)))
        print("  -> DEBUG: Results loaded. Scraping all specified values...")

        # Helper function to safely scrape each element by XPath
        def scrape_xpath(xpath, name):
            try:
                value = driver.find_element(By.XPATH, xpath).text.strip()
                production_data[name] = value
                print(f"  -> SUCCESS: Found '{name}': {value}")
                return value
            except:
                production_data[name] = "Not Found"
                print(f"  -> ❌ FAILED: Could not find '{name}'")
                return "Not Found"

        # Scrape all 15 values using the XPaths you provided
        scrape_xpath(rework_order_xpath, "Rework Order Number")
        device_id = scrape_xpath('//*[@id="scroller"]/div/div/section/div[3]/div[2]', "Device ID")
        scrape_xpath('//*[@id="scroller"]/div/div/section/div[2]/div[2]/div[1]/div/span', "Device Barcode")
        self_test = scrape_xpath('//*[@id="scroller"]/div/div/section/div[4]/div[2]/div[1]/div/span', "Self Test Result")
        cal_successful = scrape_xpath('//*[@id="scroller"]/div/div/section/div[5]/div[2]', "Test Resistor LEDs On")
        water_damage = scrape_xpath('//*[@id="scroller"]/div/div/section/div[6]/div[2]/div[1]/div/span', "Other Defects Found")
        scrape_xpath('//*[@id="scroller"]/div/div/section/div[7]/div[2]', "Cloud Functional Test Result")
        scrape_xpath('//*[@id="scroller"]/div/div/section/div[8]/div[2]/div[1]/div/span', "Test result description")
        scrape_xpath('//*[@id="scroller"]/div/div/section/div[9]/div[2]', "Probe 1")
        scrape_xpath('//*[@id="scroller"]/div/div/section/div[10]/div[2]', "Probe 2")
        scrape_xpath('//*[@id="scroller"]/div/div/section/div[11]/div[2]', "Probe 3")
        scrape_xpath('//*[@id="scroller"]/div/div/section/div[12]/div[2]', "Probe 4")
        scrape_xpath('//*[@id="scroller"]/div/div/section/div[13]/div[2]', "Signal strength (RSRP)")
        scrape_xpath('//*[@id="scroller"]/div/div/section/div[14]/div[2]', "Battery (mV)")
        scrape_xpath('//*[@id="scroller"]/div/div/section/div[15]/div[2]', "Result")
        
        production_data['device_id_ok'] = "Yes" if (device_id == serial) else "No"
        production_data['water_damage_ok'] = "Yes" if (water_damage == 'N') else "No"
        production_data['cal_successful_ok'] = "Yes" if (cal_successful == 'Y') else "No"
        production_data['self_test_ok'] = "Yes" if (self_test == 'Pass') else "No"

    except Exception as e:
        print(f"  -> ❌ An error occurred on the production app: {e}")
    
    return production_data

def check_and_approve_calibration(driver, wait):
    """Checks for calibration status on the first website. Currently simplified."""
    return "Not Checked"

def process_serial(driver, wait, serial):
    """Processes a serial on both websites and combines the results."""
    print(f"\nProcessing serial: {serial}...")
    test_timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    try:
        print("  -> Processing on Exact Portal...")
        driver.get(config.HARDWARE_URL)
        serial_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '#search')))
        serial_input.clear()
        serial_input.send_keys(serial)
        serial_input.send_keys(Keys.RETURN)
        serial_link = wait.until(EC.element_to_be_clickable((By.XPATH, f"//a[contains(text(), '{serial}')]")))
        serial_link.click()

        status_value_selector = '#root > div > main > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(1) > div > div > div:nth-child(5) > div:nth-child(6) > div > span'
        device_status = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, status_value_selector))).text.strip()
        if 'offline' in device_status.lower():
            return {"Date": test_timestamp, "serial": serial, "device_status": device_status, "status": "FAIL"}

        last_updated = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '#root > div > main > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(2) > div > div > div:nth-child(2) > div:nth-child(1) > span:nth-child(2)' ))).text.strip()
        firmware = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '#root > div > main > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(1) > div > div > div:nth-child(7) > div:nth-child(1) > span:nth-child(2)' ))).text.strip()
        
        ambient_temp_text = ""
        try:
            ambient_temp_text = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '#root > div > main > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(2) > div > div > div:nth-child(2) > div:nth-child(10) > span:nth-child(2)'))).text.strip()
        except TimeoutException:
            print("  -> ⚠️ Warning: Could not find ambient temp for this device.")
        
        battery_text = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '#root > div > main > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(1) > div > div > div:nth-child(7) > div:nth-child(2) > span.grey'))).text.strip()
        power_mode = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '#root > div > main > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(3) > div > div > div:nth-child(2) > div > div:nth-child(2) > div:nth-child(4) > span:nth-child(2)' ))).text.strip()
        
        battery_val = float(battery_text.replace('%','').replace('V','').replace('(','').replace(')','').strip()) if battery_text else 0.0
        ambient_temp = float(ambient_temp_text) if ambient_temp_text else 0.0

        firmware_ok = (firmware == "2.0.0")
        battery_ok = (battery_val == 100.0 or battery_val > config.MIN_BATTERY_VOLTAGE)
        ambient_temp_ok = (config.MIN_AMBIENT_TEMP < ambient_temp < config.MAX_AMBIENT_TEMP)
        power_mode_ok = (power_mode.lower() == config.EXPECTED_POWER_MODE)
        calibration_status = check_and_approve_calibration(driver, wait)
        calibration_ok = True

        first_site_results = {"serial": serial, "Last Updated": last_updated, "device_status": device_status, "firmware": firmware, "battery_v": battery_val, "ambient_temp_c": ambient_temp, "power_mode": power_mode, "calibration": calibration_status}
        production_results = scrape_production_data(driver, wait, serial)
        final_results = {**first_site_results, **production_results}
        
        device_id_ok = (production_results.get('device_id_ok') == 'Yes')
        self_test_ok = (production_results.get('self_test_ok') == 'Yes')
        water_damage_ok = (production_results.get('water_damage_ok') == 'Yes')
        cal_successful_ok = (production_results.get('cal_successful_ok') == 'Yes')

        all_checks_passed = all([firmware_ok, battery_ok, ambient_temp_ok, power_mode_ok, calibration_ok, device_id_ok, self_test_ok, water_damage_ok, cal_successful_ok])
        
        status = "PASS" if all_checks_passed else "FAIL"
        if 'sleeping' in device_status.lower():
            status = "Need Inspection"
        
        final_results['Date'] = test_timestamp
        final_results['status'] = status
        print(f"  -> Final Combined Status: {status}")
        
        return final_results

    except (TimeoutException, NoSuchElementException) as e:
        print(f"❌ Failed to process {serial}. Error: {e}")
        return {"Date": test_timestamp, "serial": serial, "status": "FAIL", "error": str(e)}