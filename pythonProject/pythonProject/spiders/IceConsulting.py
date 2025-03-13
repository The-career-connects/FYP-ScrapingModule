import scrapy
from scrapy.selector import Selector
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import urljoin

class DevsincSpider(scrapy.Spider):
    name = "IceCons_spider"
    allowed_domains = ["apply.workable.com"]
    start_urls = ["https://apply.workable.com/ice-consulting/"]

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
        Use Selenium to load the main jobs page and extract job links.
        """
        self.driver.get(response.url)

        # Wait for job links to appear; adjust the CSS selector and timeout as needed
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'a.styles--3qpm9'))
        )

        rendered_html = self.driver.page_source
        sel = Selector(text=rendered_html)

        # Extract job links - they're anchor tags with class="styles--1OnOt"
        #class ="styles--3qpm9"
        job_links = sel.css('a.styles--3qpm9::attr(href)').getall()
        self.logger.info(f"Found {len(job_links)} job links on the page.")

        for link in job_links:
            absolute_link = urljoin("https://apply.workable.com", link)
            yield scrapy.Request(url=absolute_link, callback=self.parse_job_details_selenium)

    def parse_job_details_selenium(self, response):
        """
        For each job page, use Selenium to load the page fully and then extract details.
        """
        self.driver.get(response.url)

        # Wait for the "requirements" section to appear
        # Adjust the selector and timeout if needed
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'section[data-ui="job-requirements"]'))
        )

        rendered_html = self.driver.page_source
        sel = Selector(text=rendered_html)

        # 1. Extract job title
        title = sel.css('h1::text').get(default='N/A').strip()

        # 2. Extract location
        location = sel.css('span.styles--QTMDv.styles--2TdGW::text').get()
        location = location.strip() if location else 'N/A'

        # 3. Extract job description
        #    Check section with data-ui="job-description"
        description_section = sel.css('section[data-ui="job-description"]')
        description_lis = description_section.css('ul li::text').getall()
        description = [d.strip() for d in description_lis if d.strip()]

        # If description is empty, fallback to the first paragraph in the same section
        if not description:
            alt_description_p = description_section.css('p::text').get()
            if alt_description_p:
                alt_description_p = alt_description_p.strip()
                description = [alt_description_p]

        # 4. Extract requirements
        requirements_section = sel.css('section[data-ui="job-requirements"]')
        requirements_lis = requirements_section.css('ul li::text').getall()
        requirements = [r.strip() for r in requirements_lis if r.strip()]

        # If requirements is empty, fallback to all paragraph elements in the same section
        if not requirements:
            req_paragraphs = requirements_section.css('p::text').getall()
            fallback_requirements = [rp.strip() for rp in req_paragraphs if rp.strip()]
            if fallback_requirements:
                requirements = fallback_requirements

        yield {
            'Company': 'ICE Consulting',
            'Title': title,
            'Location': location,
            'Description': description,  # list of lines from the <ul> or fallback paragraph
            'Requirements': requirements or None,  # list of lines from the second <ul> or fallback paragraphs
            'URL': response.url
        }

    def closed(self, reason):
        """
        Close the Selenium driver when the spider finishes.
        """
        self.driver.quit()
        self.logger.info(f"Spider closed because: {reason}")
