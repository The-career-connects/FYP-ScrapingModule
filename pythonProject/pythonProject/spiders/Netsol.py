import scrapy
from urllib.parse import urljoin
import re


class NetsolSpider(scrapy.Spider):
    name = "netsol_spider"
    allowed_domains = ["careers.netsoltech.com"]
    start_urls = ["https://careers.netsoltech.com/openings/"]

    def parse(self, response):
        # Extract all job listings
        jobs = response.css("div.posts-loop-content div.loop-item-content")

        for job in jobs:
            title = job.css("a::text").get(default="N/A").strip()
            job_link = job.css("a::attr(href)").get()
            location = job.css("p span.job-location a::text").get(default="N/A").strip()

            if job_link:
                absolute_link = urljoin(response.url, job_link)
                yield scrapy.Request(url=absolute_link, callback=self.parse_job_details, meta={
                    'title': title,
                    'location': location,
                    'url': absolute_link
                })

    def parse_job_details(self, response):
        title = response.meta['title']
        location = response.meta['location']
        job_url = response.meta['url']

        # Extract job description
        description_elements = response.css("div.job-desc p *::text").getall()

        if len(description_elements) >= 3:
            description = " ".join(response.css("div.job-desc p:nth-of-type(3) *::text").getall()).strip()
        else:
            description = "N/A"

        # If the description is 'Qualification', extract from 4th <p>
        if description.strip().lower() == "qualification":
            description = " ".join(response.css("div.job-desc p:nth-of-type(4) *::text").getall()).strip()

        # If the description has less than 4 words, extract from 5th <p>
        if len(description.split()) < 4:
            description = " ".join(response.css("div.job-desc p:nth-of-type(5) *::text").getall()).strip()

        description = re.sub(r'\s+', ' ', description)  # Remove extra spaces

        # Extract job requirements (first <ul> inside div.job-desc)
        requirements_raw = response.css("div.job-desc ul:first-of-type li *::text").getall()
        requirements = [re.sub(r'\s+', ' ', req).strip() for req in requirements_raw if req.strip()]

        # If requirements are empty, extract from 34th <p>
        if not requirements:
            requirements = " ".join(response.css("div.job-desc p:nth-of-type(34) *::text").getall()).strip()

        yield {
            'Company': 'Netsol',
            'Title': title,
            'Location': location,
            'Description': description,
            'Requirements': requirements,
            'URL': job_url
        }
