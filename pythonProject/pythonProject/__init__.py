from selenium import webdriver
from selenium.webdriver.chrome.options import Options

def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)

    # Ensure Selenium does NOT retain state between spiders
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--incognito")  # Force fresh session
    chrome_options.add_argument("--disable-cache")  # Prevent previous caching
    chrome_options.add_argument("--disable-application-cache")
    chrome_options.add_argument("--disable-session-crashed-bubble")  # Avoid session recovery popups

    self.driver = webdriver.Chrome(options=chrome_options)
