# File: browser_actions.py
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import NoSuchElementException # Import this exception
from selenium.webdriver.edge.options import Options as EdgeOptions
import time

# Import variables from our config file
import config

def setup_driver():
    """Initializes and returns a Selenium Edge WebDriver that uses a dedicated user profile."""
    print("🚀 Setting up browser with automation profile...")
    
    options = EdgeOptions()
    options.use_chromium = True
    options.add_argument(r"--user-data-dir=C:\Users\Govin\Edge_Automation_Profile")
    
    driver = webdriver.Edge(options=options)
    return driver

def login_to_portal(driver):
    """Navigates to the portal and logs in if not already logged in from the profile."""
    print(f"Checking login status for {config.USERNAME}...")
    driver.get(config.BASE_URL)
    time.sleep(3) # Give the page a moment to load and check the profile

    try:
        # --- CORRECTED LOGIC ---
        # Try to find the email field. If it's not found, we're already logged in.
        email_field = driver.find_element(By.NAME, "email")
        print("  -> Login form detected. Entering credentials...")
        
        # If the email field was found, then type the email and password
        email_field.send_keys(config.USERNAME)
        password_field = driver.find_element(By.NAME, "password")
        password_field.send_keys(config.PASSWORD)
        password_field.send_keys(Keys.RETURN)
        time.sleep(5) # Wait for login to complete
        print("✅ Login successful!")

    except NoSuchElementException:
        # If the email field couldn't be found, we assume we're already logged in.
        print("✅ Already logged in from browser profile.")