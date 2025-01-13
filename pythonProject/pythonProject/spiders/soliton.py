import scrapy
from scrapy.selector import Selector
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import urljoin

class SolitonSpider(scrapy.Spider):
    name = "soliton_spider"
    allowed_domains = ["www.solitontechnologies.com"]
    start_urls = ['https://www.solitontechnologies.com/careers']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                                    "Chrome/115.0.0.0 Safari/537.36")
        self.driver = webdriver.Chrome(options=chrome_options)

    def parse(self, response):
        self.driver.get(response.url)

        # Wait until at least one job link appears
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'div.item.text-left.p-4 h4 a'))
        )

        rendered_html = self.driver.page_source
        sel = Selector(text=rendered_html)

        # Extract job links
        job_links = sel.css('div.item.text-left.p-4 h4 a::attr(href)').getall()

        for link in job_links:
            absolute_link = urljoin(response.url, link)
            yield scrapy.Request(url=absolute_link, callback=self.parse_job_selenium)

    def parse_job_selenium(self, response):
        self.driver.get(response.url)

        # Wait for the p tags that contain location and title to appear
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'p.m-0.text-white.pl-5'))
        )

        rendered_html = self.driver.page_source
        sel = Selector(text=rendered_html)

        # Extract location and title
        p_tags = sel.css('p.m-0.text-white.pl-5::text').getall()
        location = p_tags[0].strip() if len(p_tags) > 0 else 'N/A'
        title = p_tags[1].strip() if len(p_tags) > 1 else 'N/A'

        # 1. Try to get description from the first span tag
        description = sel.css('span::text').get(default='N/A')
        if description is not None:
            description = description.strip()

        # If description is 'N/A' or empty, try from <p> in div.mt-2
        if not description or description == 'N/A':
            alt_description = sel.css('div.mt-2 p::text').get()
            if alt_description:
                description = alt_description.strip()

        # 2. Try to get requirements from the second ul with li span tags
        requirements_list = sel.css('ul:nth-of-type(2) li span::text').getall()
        requirements_list = [req.strip() for req in requirements_list if req.strip()]

        # If requirements_list is empty, try without span, directly li::text
        if not requirements_list:
            alt_requirements_list = sel.css('ul:nth-of-type(2) li::text').getall()
            requirements_list = [req.strip() for req in alt_requirements_list if req.strip()]

        yield {
            'Company': 'Soliton',
            'Title': title,
            'Location': location,
            'Description': description if description else 'N/A',
            'Requirements': requirements_list,
            'URL': response.url
        }

    def closed(self, reason):
        self.driver.quit()
