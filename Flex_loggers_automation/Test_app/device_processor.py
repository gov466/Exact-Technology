# File: device_processor.py
import time
from datetime import date
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import config
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def scrape_production_data(driver, wait, serial):
    """Navigates to the production app and scrapes specific, required details."""
    print("  -> Navigating to Flex Production App...")
    production_data = {}
    try:
        driver.get(config.PRODUCTION_APP_URL)
        time.sleep(5)

        search_bar_xpath = "//input[@placeholder='Search Check Device']"
        
        print("  -> DEBUG: Waiting for search bar with stable XPath...")
        search_bar = wait.until(EC.element_to_be_clickable((By.XPATH, search_bar_xpath)))
        time.sleep(1)
        
        # --- NEW: Using JavaScript to reliably clear the search bar ---
        print("  -> DEBUG: Clearing search bar with JavaScript...")
        driver.execute_script("arguments[0].value = '';", search_bar)
        # Dispatch an 'input' event to ensure the app recognizes the change
        driver.execute_script("arguments[0].dispatchEvent(new Event('input', { 'bubbles': true }));", search_bar)
        
        print("  -> DEBUG: Setting search bar value with JavaScript...")
        driver.execute_script("arguments[0].value = arguments[1];", search_bar, serial)
        driver.execute_script("arguments[0].dispatchEvent(new Event('change', { 'bubbles': true }));", search_bar)
        
        print("  -> DEBUG: Pressing Enter to submit search...")
        search_bar.send_keys(Keys.RETURN)

        rework_order_selector = "#scroller > div > div > section > div:nth-child(1) > div.SlideshowPage__value.SlideshowPage__value--white-space.undefined > div.ASTappable.SlideshowPage__value-display > div > span"
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, rework_order_selector)))
        print("  -> DEBUG: Results loaded. Scraping specific values...")

        def scrape_value(selector, name):
            try:
                value = driver.find_element(By.CSS_SELECTOR, selector).text.strip()
                production_data[name] = value
                return value
            except:
                production_data[name] = "Not Found"
                return "Not Found"

        scrape_value(rework_order_selector, "Rework Order Number")
        device_id = scrape_value("#scroller > div > div > section > div:nth-child(3) > div.SlideshowPage__value.SlideshowPage__value--white-space.undefined > div.ASTappable.SlideshowPage__value-display > div > span", "Device ID")
        water_damage = scrape_value("#scroller > div > div > section > div:nth-child(5) > div.SlideshowPage__value.SlideshowPage__value--white-space.undefined > div.ASTappable.SlideshowPage__value-display > div > span", "Water Damage")
        cal_successful = scrape_value("#scroller > div > div > section > div:nth-child(6) > div.SlideshowPage__value.SlideshowPage__value--white-space.undefined > div.ASTappable.SlideshowPage__value-display > div > span", "Calibration Successful")
        self_test = scrape_value("#scroller > div > div > section > div:nth-child(7) > div.SlideshowPage__value.SlideshowPage__value--white-space.undefined > div.ASTappable.SlideshowPage__value-display > div > span", "Self Test Result")
        
        production_data['device_id_ok'] = (device_id == serial)
        production_data['water_damage_ok'] = (water_damage == 'N')
        production_data['cal_successful_ok'] = (cal_successful == 'Y')
        production_data['self_test_ok'] = (self_test == 'Pass')
        print(f"  -> Scraped production data: {production_data}")

    except Exception as e:
        print(f"  -> ❌ An error occurred on the production app: {e}")
    
    return production_data

def check_and_approve_calibration(driver, wait):
    """Checks for calibration status and approves if necessary."""
    try:
        view_client_btn_selector = '#root > div > main > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(1) > div > div > div:nth-child(1) > div > div > div:nth-child(2) > div > div > button'
        wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, view_client_btn_selector))).click()
        
        pass_status_selector = '#root > div > main > div.hardware-stats > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(4) > div > div > div > div.exact_basicTable > table > tbody > tr:nth-child(1) > td:nth-child(3) > div > div:nth-child(2)'
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, pass_status_selector)))
        print("  -> ✅ Calibration has already passed.")
        return "Already Passed"

    except (NoSuchElementException, TimeoutException):
        print("  -> Calibration needs approval. Attempting to approve...")
        try:
            menu_btn_selector = '#root > div > main > div.hardware-stats > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(4) > div > div > div > div.exact_basicTable > table > tbody > tr:nth-child(1) > td:nth-child(6) > div > button'
            wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, menu_btn_selector))).click()
            
            approve_menu_item_selector = 'body > div.MuiPopover-root > div.MuiPaper-root > ul > li'
            wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, approve_menu_item_selector))).click()
            
            approved_by_input_selector = 'body > div.MuiDialog-root > div.MuiDialog-container.MuiDialog-scrollPaper > div > div > div:nth-child(4) > div:nth-child(2) > div.MuiFormControl-root.MuiTextField-root.textField.mode-2.MuiFormControl-fullWidth > div'
            approve_button_selector = 'body > div.MuiDialog-root > div.MuiDialog-container.MuiDialog-scrollPaper > div > div > div:nth-child(8) > div > div > div:nth-child(2) > div > div > button > div'

            approved_by_field = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, approved_by_input_selector)))
            approved_by_field.click()
            approved_by_field.send_keys("Cesar Bello")

            driver.find_element(By.CSS_SELECTOR, approve_button_selector).click()

            print("  -> ✅ Calibration approved successfully.")
            return "Approved"

        except Exception as e:
            print(f"  -> ❌ Failed to complete approval process: {e}")
            return "Approval Failed"

def process_serial(driver, wait, serial):
    """Processes a serial on both websites and combines the results."""
    print(f"\nProcessing serial: {serial}...")
    try:
        # --- PART 1: Process on the first website ---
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
        print(f"  -> Device status is: {device_status}")

        if 'offline' in device_status.lower():
            return {"Date": date.today().strftime('%Y-%m-%d'), "serial": serial, "device_status": device_status, "status": "FAIL"}

        try:
            last_updated_selector = '#root > div > main > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(2) > div > div > div:nth-child(2) > div:nth-child(1) > span:nth-child(2)'
            last_updated = driver.find_element(By.CSS_SELECTOR, last_updated_selector).text.strip()
        except:
            last_updated = "N/A"
        
        firmware_selector = '#root > div > main > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(1) > div > div > div:nth-child(7) > div:nth-child(1) > span:nth-child(2)'
        firmware = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, firmware_selector))).text.strip()
        
        try:
            ambient_temp_selector = '#root > div > main > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(2) > div > div > div:nth-child(2) > div:nth-child(10) > span:nth-child(2)'
            ambient_temp_text = driver.find_element(By.CSS_SELECTOR, ambient_temp_selector).text.strip()
        except:
            ambient_temp_text = ""
            print("  -> ⚠️ Warning: Could not find ambient temp with the specified selector.")
        
        battery_text = driver.find_element(By.CSS_SELECTOR, '#root > div > main > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(1) > div > div > div:nth-child(7) > div:nth-child(2) > span.grey').text.strip()
        power_mode = driver.find_element(By.CSS_SELECTOR, '#root > div > main > div.MuiGrid-root.MuiGrid-container.MuiGrid-spacing-xs-3 > div:nth-child(3) > div > div > div:nth-child(2) > div > div:nth-child(2) > div:nth-child(4) > span:nth-child(2)').text.strip()
        
        battery_val = float(battery_text.replace('%','').replace('V','').replace('(','').replace(')','').strip()) if battery_text else 0.0
        ambient_temp = float(ambient_temp_text) if ambient_temp_text else 0.0

        firmware_ok = (firmware == "2.0.0")
        battery_ok = (battery_val == 100.0 or battery_val > config.MIN_BATTERY_VOLTAGE)
        ambient_temp_ok = (config.MIN_AMBIENT_TEMP < ambient_temp < config.MAX_AMBIENT_TEMP)
        power_mode_ok = (power_mode.lower() == config.EXPECTED_POWER_MODE)
        calibration_status = check_and_approve_calibration(driver, wait)
        calibration_ok = calibration_status in ["Already Passed", "Approved"]

        first_site_results = {"serial": serial, "Last Updated": last_updated, "device_status": device_status, "firmware": firmware, "battery_v": battery_val, "ambient_temp_c": ambient_temp, "power_mode": power_mode, "calibration": calibration_status}

        # --- PART 2: Process on the second website ---
        production_results = scrape_production_data(driver, wait, serial)

        # --- PART 3: Combine results and determine final status ---
        final_results = {**first_site_results, **production_results}
        
        device_id_ok = production_results.get('device_id_ok', False)
        water_damage_ok = production_results.get('water_damage_ok', False)
        cal_successful_ok = production_results.get('cal_successful_ok', False)
        self_test_ok = production_results.get('self_test_ok', False)

        all_checks_passed = all([firmware_ok, battery_ok, ambient_temp_ok, power_mode_ok, calibration_ok, device_id_ok, water_damage_ok, cal_successful_ok, self_test_ok])
        
        status = "PASS" if all_checks_passed else "FAIL"
        if 'sleeping' in device_status.lower():
            status = "Need Inspection"
        
        final_results['Date'] = date.today().strftime('%Y-%m-%d')
        final_results['status'] = status
        print(f"  -> Final Combined Status: {status}")
        
        return final_results

    except (TimeoutException, NoSuchElementException) as e:
        print(f"❌ Failed to process {serial}. Error: {e}")
        return {"Date": date.today().strftime('%Y-%m-%d'), "serial": serial, "status": "FAIL", "error": str(e)}