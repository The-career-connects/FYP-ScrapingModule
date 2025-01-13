# i2c_jobs/spiders/jobs_spider.py
import scrapy
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from scrapy.selector import Selector
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import urljoin

class i2c(scrapy.Spider):
    name = "i2ci_spider"
    allowed_domains = ["careers.i2cinc.com"]
    start_urls = ['https://careers.i2cinc.com/en/sites/i2csitelhr/requisitions']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        chrome_options = Options()
        chrome_options.add_argument("--headless")  # run headless
        self.driver = webdriver.Chrome(options=chrome_options)

    def parse(self, response):
        """
        Use Selenium to load the page and then parse the HTML with Scrapy.
        """
        # Open the page with Selenium
        self.driver.get(response.url)

        # Wait for job links to appear (adjust selector and timeout as needed)
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'a.job-list-item__link'))
        )

        # Once content is loaded, get rendered HTML
        rendered_html = self.driver.page_source
        sel = Selector(text=rendered_html)

        # Extract job links
        job_links = sel.css('a.job-list-item__link::attr(href)').getall()

        for link in job_links:
            absolute_link = urljoin(response.url, link)
            yield scrapy.Request(url=absolute_link, callback=self.parse_job_selenium)

        # Handle pagination if there's a "Next" page (example selector)
        next_page = sel.css('a.next-page::attr(href)').get()
        if next_page:
            absolute_next = urljoin(response.url, next_page)
            yield scrapy.Request(url=absolute_next, callback=self.parse)

    def parse_job_selenium(self, response):
        # Use Selenium again for each job page
        self.driver.get(response.url)

        # Wait for the job title to appear
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'h1.heading.job-details__title'))
        )

        rendered_html = self.driver.page_source
        sel = Selector(text=rendered_html)

        # Extract data
        title = sel.css('h1.heading.job-details__title::text').get(default='N/A').strip()

        ul_tags = sel.css('ul')
        job_description = ''
        if len(ul_tags) >= 1:
            job_description_list = sel.css('ul:nth-of-type(1) li::text').getall()
            job_description = ' '.join([desc.strip() for desc in job_description_list if desc.strip()])

        requirements = ''
        if len(ul_tags) >= 3:
            requirements_list = sel.css('ul:nth-of-type(3) li::text').getall()
            requirements = ' '.join([req.strip() for req in requirements_list if req.strip()])

        url = response.url

        yield {
            'Company': 'i2c',
            'Title': title,
            'Location': "Lahore",
            'Description': job_description,
            'Requirements': requirements,
            'URL': url
        }

    def closed(self, reason):
        # Close the Selenium browser when spider finishes
        self.driver.quit()
