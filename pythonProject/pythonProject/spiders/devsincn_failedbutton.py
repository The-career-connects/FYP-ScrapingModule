import scrapy
from scrapy.selector import Selector
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import urljoin

class DevsincSpider(scrapy.Spider):
    name = "devsincn_spider"
    allowed_domains = ["apply.workable.com"]
    start_urls = ["https://apply.workable.com/devsinc-17/"]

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
        Use Selenium to load the main jobs page and repeatedly click the "Show More" button
        (which has class="button--2de5X button--14TuV primary--1i8dF styles--2kocx styles--3-bqh")
        to load all job listings, then extract job links.
        """
        self.driver.get(response.url)

        # Wait for initial job links or any element to confirm page load
        WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'a.styles--1OnOt'))
        )

        # Attempt to click "Show More" multiple times
        # to ensure all jobs are loaded before extracting
        max_clicks = 10  # or a suitable number to prevent infinite loops
        for _ in range(max_clicks):
            try:
                # Wait up to 5 seconds for the button to be clickable each time
                show_more_button = WebDriverWait(self.driver, 20).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR,
                        'button.button--2de5X.button--14TuV.primary--1i8dF.styles--2kocx.styles--3-bqh'))
                )
                self.logger.info("Clicking 'Show More' button.")
                show_more_button.click()

                # Optionally wait for new jobs to appear
                WebDriverWait(self.driver, 20).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, 'a.styles--1OnOt'))
                )
            except Exception:
                # No more 'Show More' button or not clickable
                self.logger.info("No more 'Show More' button found or not clickable.")
                break

        # After loading all jobs, get final HTML
        rendered_html = self.driver.page_source
        sel = Selector(text=rendered_html)

        # Extract job links
        job_links = sel.css('a.styles--1OnOt::attr(href)').getall()
        self.logger.info(f"Total job links found after show more: {len(job_links)}")

        for link in job_links:
            absolute_link = urljoin("https://apply.workable.com", link)
            yield scrapy.Request(url=absolute_link, callback=self.parse_job_details_selenium)

    def parse_job_details_selenium(self, response):
        """
        Load each job page in Selenium, wait for required elements, then extract details.
        """
        self.driver.get(response.url)

        # Wait for the "requirements" section to appear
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

        # 3. Extract description (section[data-ui="job-description"])
        description_section = sel.css('section[data-ui="job-description"]')
        description_lis = description_section.css('ul li::text').getall()
        description = [d.strip() for d in description_lis if d.strip()]
        if not description:
            # Fallback to first paragraph if UL is empty
            alt_description_p = description_section.css('p::text').get()
            if alt_description_p:
                alt_description_p = alt_description_p.strip()
                description = [alt_description_p]

        # 4. Extract requirements (section[data-ui="job-requirements"])
        requirements_section = sel.css('section[data-ui="job-requirements"]')
        requirements_lis = requirements_section.css('ul li::text').getall()
        requirements = [r.strip() for r in requirements_lis if r.strip()]
        # Fallback to paragraphs if UL is empty
        if not requirements:
            req_paragraphs = requirements_section.css('p::text').getall()
            fallback_req = [rp.strip() for rp in req_paragraphs if rp.strip()]
            if fallback_req:
                requirements = fallback_req

        yield {
            'Company': 'Devsinc',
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
