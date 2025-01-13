import scrapy
from scrapy.selector import Selector
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import urljoin
import re  # Import regular expressions module

class TenPearlsSpider(scrapy.Spider):
    name = "tenpearlsn_spider"
    allowed_domains = ["10pearls.com", "10pearls.applytojob.com"]
    start_urls = ["https://10pearls.applytojob.com/apply/jobs/?city=Lahore"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Configure headless Chrome
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        # Optional: set a custom User-Agent
        chrome_options.add_argument(
            "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/115.0.0.0 Safari/537.36"
        )
        self.driver = webdriver.Chrome(options=chrome_options)

    def parse(self, response):
        """
        1) Use Selenium to load the main Lahore job openings page.
        2) Extract all job links (anchors with class="job_title_link").
        3) For each link, yield a request to parse_job_details_selenium.
        """
        self.driver.get(response.url)

        # Wait for job links (anchors with class="job_title_link") to appear
        try:
            WebDriverWait(self.driver, 20).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'a.job_title_link'))
            )
        except Exception as e:
            self.logger.error(f"Error loading job links: {e}")
            return

        rendered_html = self.driver.page_source
        sel = Selector(text=rendered_html)

        # Extract job links
        job_links = sel.css('a.job_title_link::attr(href)').getall()
        self.logger.info(f"Found {len(job_links)} jobs on the page.")

        for link in job_links:
            # Join with "https://10pearls.applytojob.com" if it's a relative path
            absolute_link = urljoin("https://10pearls.applytojob.com", link)
            yield scrapy.Request(url=absolute_link, callback=self.parse_job_details_selenium)

    def parse_job_details_selenium(self, response):
        """
        Load each job detail page with Selenium, wait for necessary elements, and extract details:
        - Title (h1.job_title)
        - Location (h3.job_meta)
        - Description (3rd <p> in div.job_description; fallback to 4th <p> after last <br> if empty)
        - Requirements (2nd <ul> in div.job_description)
        """
        self.driver.get(response.url)

        # Wait for the job_description div to appear
        try:
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'div.job_description'))
            )
        except Exception as e:
            self.logger.error(f"Error loading job description: {e}")
            return

        rendered_html = self.driver.page_source
        sel = Selector(text=rendered_html)

        # 1. Extract job title
        title = sel.css('h1.job_title::text').get(default='N/A').strip()

        # 2. Extract location
        location = sel.css('h3.job_meta::text').get()
        location = location.strip() if location else 'N/A'

        # 3. Extract description
        #    Attempt 1: The 3rd <p> in div.job_description => p:nth-of-type(3)
        description_paragraph = sel.css('div.job_description p:nth-of-type(3)::text').get()
        description = description_paragraph.strip() if description_paragraph else ''
        #    If description is still empty, fallback to the 2nd <p>
        if not description:
            description_p2 = sel.css('div.job_description p:nth-of-type(2)::text').get()
            description = description_p2.strip() if description_p2 else 'N/A'

        #    Check if description is empty or 'N/A'
        if not description or description.lower() == 'n/a':
            # Attempt 2: The 4th <p> in div.job_description => p:nth-of-type(4)
            description_p4_html = sel.css('div.job_description p:nth-of-type(4)').get()
            if description_p4_html:
                # Use regular expressions to extract text after the last <br>
                # This assumes that <br> tags are present in the HTML string
                # and that the desired text starts with "we are"
                br_splits = re.split(r'<br\s*/?>', description_p4_html, flags=re.IGNORECASE)
                last_br_text = br_splits[-1].strip()

                # Check if the last_br_text starts with "we are" (case-insensitive)

                description = last_br_text


        # 4. Extract requirements
        #    The 2nd <ul> in div.job_description => ul:nth-of-type(2)
        requirements_list = sel.css('div.job_description ul:nth-of-type(2) li::text').getall()
        requirements = [r.strip() for r in requirements_list if r.strip()]

        # Output the scraped data
        yield {
            'Company': "10Pearls",
            'Title': title,
            'Location': location,
            'Description': description,  # from 3rd <p>, fallback to processed 4th <p>, then 2nd <p>
            'Requirements': requirements,  # from 2nd <ul> li
            'URL': response.url
        }

    def closed(self, reason):
        """
        Quit Selenium driver when done.
        """
        self.driver.quit()
        self.logger.info(f"Spider closed because: {reason}")
