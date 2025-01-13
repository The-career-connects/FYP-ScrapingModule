import scrapy
from urllib.parse import urljoin

class ConfizSpider(scrapy.Spider):
    name = "confiz_spider"
    allowed_domains = ["confiz.simplicant.com"]
    start_urls = ['https://confiz.simplicant.com/?country=PK']

    def parse(self, response):
        # Extract all job links
        links = response.css('a.list-group-item::attr(href)').getall()
        for link in links:
            absolute_link = urljoin(response.url, link)
            yield scrapy.Request(url=absolute_link, callback=self.parse_job_details)

    def parse_job_details(self, response):
        # Extract title
        title = response.css('h1.heading::text').get(default='N/A').strip()

        # Extract location: first li under ul.list-inline.list-job-specifics
        location = response.css('ul.list-inline.list-job-specifics li::text').get()
        if location:
            location = location.strip()
        else:
            location = 'N/A'

        # Extract description: first p under div.job-details
        description = response.css('div.job-details p::text').get()
        if description:
            description = description.strip()
        else:
            description = 'N/A'

        # Extract requirements: second ul under div.job-details
        # Assuming the second ul is indeed the requirements ul
        requirements_list = response.css('div.job-details ul:nth-of-type(2) li::text').getall()
        requirements = [req.strip() for req in requirements_list if req.strip()]

        yield {
            'Company': 'Confiz',
            'Title': title,
            'Location': location,
            'Description': description,
            'Requirements': requirements,
            'URL': response.url
        }
