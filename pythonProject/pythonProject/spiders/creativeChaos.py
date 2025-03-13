import scrapy
from scrapy.selector import Selector
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import urljoin
import time

class CreativeChaosSpider(scrapy.Spider):
    name = "creativeC_spider"
    allowed_domains = ["apply.workable.com"]
    start_urls = ["https://apply.workable.com/creativechaos/#jobs"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        chrome_options = Options()
        chrome_options.add_argument("--headless")  # Run in headless mode
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")  # Bypass bot detection
        chrome_options.add_argument(
            "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/115.0.0.0 Safari/537.36"
        )

        self.driver = webdriver.Chrome(options=chrome_options)

    def parse(self, response):
        """
        Use Selenium to load all jobs dynamically by clicking "Show more" button.
        """
        self.driver.get(response.url)

        # Wait for job links to appear
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'a.styles--1OnOt'))
        )

        # Keep clicking the "Show more" button until no more jobs load
        while True:
            try:
                show_more_button = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[data-ui="load-more-button"]'))
                )
                self.logger.info("Clicking 'Show More' button to load more jobs...")
                self.driver.execute_script("arguments[0].click();", show_more_button)
                time.sleep(3)  # Wait for jobs to load
            except Exception:
                self.logger.info("No more jobs to load.")
                break  # Exit the loop when button disappears

        # Get the final loaded HTML
        rendered_html = self.driver.page_source
        sel = Selector(text=rendered_html)

        # Extract job links
        job_links = sel.css('a.styles--1OnOt::attr(href)').getall()
        self.logger.info(f"Found {len(job_links)} job links after loading all jobs.")

        for link in job_links:
            absolute_link = urljoin("https://apply.workable.com", link)
            yield scrapy.Request(url=absolute_link, callback=self.parse_job_details_selenium)

    def parse_job_details_selenium(self, response):
        """
        Extract job details from each job page.
        """
        self.driver.get(response.url)

        # Wait for the "requirements" section to load
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'section[data-ui="job-requirements"]'))
        )

        rendered_html = self.driver.page_source
        sel = Selector(text=rendered_html)

        # Extract job title
        title = sel.css('h1::text').get(default='N/A').strip()

        # Extract location
        location = sel.css('span.styles--QTMDv.styles--2TdGW::text').get()
        location = location.strip() if location else 'N/A'

        # Extract job description
        description_section = sel.css('section[data-ui="job-description"]')
        description_lis = description_section.css('ul li::text').getall()
        description = [d.strip() for d in description_lis if d.strip()]

        # If description is empty, fallback to paragraph text
        if not description:
            alt_description_p = description_section.css('p::text').get()
            if alt_description_p:
                description = [alt_description_p.strip()]

        # Extract job requirements
        requirements_section = sel.css('section[data-ui="job-requirements"]')
        requirements_lis = requirements_section.css('ul li::text').getall()
        requirements = [r.strip() for r in requirements_lis if r.strip()]

        # If requirements are empty, extract from paragraph tags
        if not requirements:
            req_paragraphs = requirements_section.css('p::text').getall()
            requirements = [rp.strip() for rp in req_paragraphs if rp.strip()]

        yield {
            'Company': 'Creative Chaos',
            'Title': title,
            'Location': location,
            'Description': description,
            'Requirements': requirements or None,
            'URL': response.url
        }

    def closed(self, reason):
        """
        Close the Selenium driver when the spider finishes.
        """
        self.driver.quit()
        self.logger.info(f"Spider closed because: {reason}")
