import time
from bs4 import BeautifulSoup
from selenium import webdriver

SPORTS_REFERENCE_URL = "https://www.espn.com/mens-college-basketball/team/stats/_/id/41"
USER_AGENT = "Mozilla/5.0 (compatible; ESILV-Lab-Advanced/1.0; educational use)"
HEADLESS = False

def make_driver(headless=HEADLESS):
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1400,1000")
    # options.add_argument(f"--user-agent={USER_AGENT}")
    options.set_capability("goog:loggingPrefs", {"performance": "ALL"})
    return webdriver.Chrome(options=options)

driver = make_driver()
driver.get(SPORTS_REFERENCE_URL)     
time.sleep(4)

soup = BeautifulSoup(driver.page_source, "html.parser")
print(driver.title)

driver.quit()
