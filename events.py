from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup

# Headless Chrome setup
options = Options()
options.add_argument("--headless")
options.add_argument("--disable-gpu")
options.add_argument("--window-size=1920,1080")
options.add_argument("--log-level=3")

driver = webdriver.Chrome(options=options)
driver.get("https://insider.in/all-events-in-hyderabad")

try:
    # Wait for any event card to appear
    WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div.card-content, div.card"))
    )
except:
    print("⚠️ Timeout: No event cards found. Page may have changed.")
    driver.quit()
    exit()

# Parse page
html = driver.page_source
soup = BeautifulSoup(html, "html.parser")

# Try both selectors
events = soup.select("div.card-content") or soup.select("div.card")

if not events:
    print("⚠️ No events found in parsed HTML.")
else:
    for event in events:
        title = event.select_one("h3")
        date = event.select_one(".date")
        location = event.select_one(".venue")
        link = event.find_parent("a")

        title_text = title.text.strip() if title else "No title"
        date_text = date.text.strip() if date else "No date"
        location_text = location.text.strip() if location else "No location"
        link_url = f"https://insider.in{link['href']}" if link else "No link"

        print(f"🎫 {title_text}\n📅 {date_text}\n📍 {location_text}\n🔗 {link_url}\n---")

driver.quit()
