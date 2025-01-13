import scrapy
from scrapy.selector import Selector
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import urljoin

class TenPearlsSpider(scrapy.Spider):
    name = "tenpearls_spider"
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
        WebDriverWait(self.driver, 20).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'a.job_title_link'))
        )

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
        - Description (3rd <p> in div.job_description; fallback to 4th <p> if empty)
        - Requirements (2nd <ul> in div.job_description)
        """
        self.driver.get(response.url)

        # Wait for the job_description div to appear
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'div.job_description'))
        )

        rendered_html = self.driver.page_source
        sel = Selector(text=rendered_html)

        # 1. Title
        title = sel.css('h1.job_title::text').get(default='N/A').strip()

        # 2. Location
        location = sel.css('h3.job_meta::text').get()
        location = location.strip() if location else 'N/A'

        # 3. Description: the 3rd <p> in div.job_description => p:nth-of-type(3)
        description_paragraph = sel.css('div.job_description p:nth-of-type(3)::text').get()
        if description_paragraph:
            description_paragraph = description_paragraph.strip()
        else:
            description_paragraph = 'N/A'

        # If description is empty or 'N/A', fall back to the 4th <p>
        if not description_paragraph or description_paragraph.lower() == 'n/a':
            alt_paragraph = sel.css('div.job_description p:nth-of-type(4)::text').get()
            if alt_paragraph:
                alt_paragraph = alt_paragraph.strip()
                description_paragraph = alt_paragraph

        # 4. Requirements: the 2nd <ul> in div.job_description => ul:nth-of-type(2)
        requirements_list = sel.css('div.job_description ul:nth-of-type(2) li::text').getall()
        requirements = [r.strip() for r in requirements_list if r.strip()]

        # Output
        yield {
            'Company': "10Pearls",
            'Title': title,
            'Location': location,
            'Description': description_paragraph,  # from 3rd <p> or fallback 4th
            'Requirements': requirements,          # from 2nd <ul> li
            'URL': response.url
        }

    def closed(self, reason):
        """
        Quit Selenium driver when done.
        """
        self.driver.quit()
        self.logger.info(f"Spider closed because: {reason}")
