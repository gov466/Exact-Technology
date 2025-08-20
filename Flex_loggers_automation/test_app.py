import os
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

# --- 1. Load Environment Variables ---
# This line reads the .env file and loads the variables into the environment
load_dotenv()

# Get credentials from environment variables
MY_EMAIL = os.getenv("APPSHEET_EMAIL")
MY_PASSWORD = os.getenv("APPSHEET_PASSWORD")

# Good practice: Check if the variables were loaded correctly
if not MY_EMAIL or not MY_PASSWORD:
    print("❌ Error: Credentials not found in .env file.")
    print("Please create a .env file with APPSHEET_EMAIL and APPSHEET_PASSWORD.")
    exit()

# --- 2. Setup Selenium Webdriver ---
# This sets up the Edge browser and a 20-second wait timer
driver = webdriver.Edge()
wait = WebDriverWait(driver, 20)
print("🚀 Browser opened.")

# --- 3. Login to AppSheet ---
try:
    print("Navigating to login page...")
    driver.get("https://www.appsheet.com/account/login")

    # Wait for the email field, enter email, and proceed
    # NOTE: The selectors below might change. You may need to inspect the page
    # and update them if the script fails here.
    email_field = wait.until(EC.presence_of_element_located((By.ID, "username")))
    email_field.send_keys(MY_EMAIL)
    # AppSheet's login might have a 'Next' button or it might proceed automatically
    # Add code here to click 'Next' if necessary.
    
    # Wait for the password field and enter password
    password_field = wait.until(EC.presence_of_element_located((By.ID, "password")))
    password_field.send_keys(MY_PASSWORD)

    # Click the final login button
    login_button = wait.until(EC.element_to_be_clickable((By.ID, "kc-login")))
    login_button.click()
    print("Login submitted. Waiting for dashboard...")

    # IMPORTANT: Wait for a specific element on the dashboard to confirm successful login
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div.NewEditor-body")))
    print("✅ Successfully logged in.")

# --- 4. Navigate to Target URL and Scrape Data ---
    target_url = "https://www.appsheet.com/start/6fccc63e-22e7-44c1-9e7f-1a3948b15612?newUser=true&onboarding=true&platform=desktop#appName=FlexProductionAppv3-222445647&view=Check%20Device"
    driver.get(target_url)
    print(f"Navigating to target URL...")

    # Define the selector for the device ID
    device_id_selector = "#scroller > div > div > section > div:nth-child(3) > div.SlideshowPage__value.SlideshowPage__value--white-space.undefined > div.ASTappable.SlideshowPage__value-display > div > span"
    
    # Wait for the element to be present on the page
    device_id_element = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, device_id_selector)))
    
    # Extract the text
    device_id = device_id_element.text.strip()
    print(f"✔️ Device ID Found: {device_id}")

except TimeoutException:
    print("❌ Script timed out. A required element was not found.")
    print("Possible reasons: \n- Login failed (incorrect credentials?).\n- A selector has changed on the website.\n- Slow network connection.")

finally:
    # --- 5. Close the Browser ---
    input("Press Enter to close browser...")
    driver.quit()
    print("Browser closed.")