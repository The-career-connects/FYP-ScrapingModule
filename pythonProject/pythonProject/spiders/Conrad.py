import scrapy
from scrapy.selector import Selector
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import urljoin

class ConradLabsSpider(scrapy.Spider):
    name = "conradlabs_spider"
    allowed_domains = ["conradlabs.com", "conradlabs.recruitease.simplisti.cc"]
    start_urls = ["https://conradlabs.com/careers/"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument(
            "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/115.0.0.0 Safari/537.36"
        )
        self.driver = webdriver.Chrome(options=chrome_options)

    def parse(self, response):
        """
        1) Use Selenium to load the careers page.
        2) Extract job detail links (anchor with class="awsm-job-item").
        3) For each link, yield a request to parse_job_details_selenium.
        """
        self.driver.get(response.url)

        # Wait for the job links to appear
        WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'a.awsm-job-item'))
        )

        rendered_html = self.driver.page_source
        sel = Selector(text=rendered_html)

        # Extract job links
        job_links = sel.css('a.awsm-job-item::attr(href)').getall()

        for link in job_links:
            absolute_link = urljoin(response.url, link)
            yield scrapy.Request(url=absolute_link, callback=self.parse_job_details_selenium)

    def parse_job_details_selenium(self, response):
        """
        Load each job detail page with Selenium, then extract details:
        - Title: h1.job-post-public-title
        - Location: h7.job-post-public-location
        - Description: 2nd <p> inside div.ql-editor
        - Requirements: 2nd <ul> inside div.ql-editor, each <li> text
        """
        self.driver.get(response.url)

        # Wait for the job title to appear
        WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'h1.job-post-public-title'))
        )

        rendered_html = self.driver.page_source
        sel = Selector(text=rendered_html)

        # Extract the title
        title = sel.css('h1.job-post-public-title::text').get(default='N/A').strip()

        # Extract the location
        location = sel.css('h7.job-post-public-location::text').get()
        location = location.strip() if location else 'N/A'

        # Extract the description: 2nd <p> in div.ql-editor => p:nth-of-type(2)
        description_paragraph = sel.css('div.ql-editor p:nth-of-type(2)::text').get()
        description = description_paragraph.strip() if description_paragraph else 'N/A'

        # Extract requirements: 2nd <ul> in div.ql-editor => ul:nth-of-type(2)
        requirements_list = sel.css('div.ql-editor ul:nth-of-type(2) li::text').getall()
        requirements = [r.strip() for r in requirements_list if r.strip()]

        # Output
        yield {
            'Company': "Conrad Labs",
            'Title': title,
            'Location': location,
            'Description': description,
            'Requirements': requirements,
            'URL': response.url
        }

    def closed(self, reason):
        """
        Quit Selenium driver when done.
        """
        self.driver.quit()
