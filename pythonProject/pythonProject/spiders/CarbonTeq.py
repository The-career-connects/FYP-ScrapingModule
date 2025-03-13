import scrapy
from urllib.parse import urljoin
import re

class CarbonTeqSpider(scrapy.Spider):
    name = "carbonteq_spider"
    allowed_domains = ["carbonteq.applytojob.com"]
    start_urls = ["https://carbonteq.applytojob.com/apply/"]

    def parse(self, response):
        # Extract all job listings
        job_listings = response.css('li.list-group-item')

        for job in job_listings:
            # Extract job title and link
            job_link = job.css('h4.list-group-item-heading a::attr(href)').get()
            job_title = job.css('h4.list-group-item-heading a::text').get(default='N/A').strip()

            # Extract location from the job listing page
            location_element = job.css('ul.list-inline.list-group-item-text li::text').get()
            location = location_element.strip() if location_element else "N/A"

            # Construct full job URL
            absolute_job_link = urljoin(response.url, job_link)

            # Follow job link and pass extracted location in meta
            yield scrapy.Request(
                url=absolute_job_link,
                callback=self.parse_job_details,
                meta={'title': job_title, 'location': location}
            )

    def parse_job_details(self, response):
        title = response.meta['title']
        location = response.meta['location']  # Get location from meta

        # Extract all ul elements from job description section
        description_section = response.css('div.col.col-xs-7.description ul')

        # Extract second ul for description
        if len(description_section) > 1:
            description_items = description_section[1].css('li::text').getall()
            description = [self.clean_text(item) for item in description_items]
        else:
            description = []

        # Extract third ul for requirements
        if len(description_section) > 2:
            requirements_items = description_section[2].css('li::text').getall()
            requirements = [self.clean_text(item) for item in requirements_items]
        else:
            requirements = []

        # Filter out jobs with empty or very short descriptions/requirements
        if not description or not requirements:
            return  # Skip storing this job

        if len(" ".join(description).split()) < 10 or len(" ".join(requirements).split()) < 10:
            return  # Skip if either has less than 10 words

        yield {
            'Company': 'Carbon Teq',
            'Title': title,
            'Location': location,
            'Description': description,
            'Requirements': requirements,
            'URL': response.url
        }

    def clean_text(self, text):
        """ Remove unwanted HTML entities and extra spaces """
        text = re.sub(r'\s+', ' ', text)  # Replace multiple spaces with single space
        text = text.replace("\xa0", " ").strip()  # Remove &nbsp; equivalent
        return text
