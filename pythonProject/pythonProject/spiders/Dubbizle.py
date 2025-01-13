import scrapy
from urllib.parse import urljoin

class DubizzleSpider(scrapy.Spider):
    name = "dubizzle_spider"
    allowed_domains = ["jobs.dubizzlelabs.com"]
    start_urls = ['https://jobs.dubizzlelabs.com/']

    def parse(self, response):
        """
        Parse the main jobs page to extract job links.
        """
        # Select the UL containing the positions
        positions_ul = response.css('ul.positions.location')
        if not positions_ul:
            self.logger.warning('No positions found on the main page.')
            return

        # For each li with class "position transition"
        job_listings = positions_ul.css('li.position.transition')
        for job in job_listings:
            # Extract both links (they lead to the same detail page)
            links = job.css('a::attr(href)').getall()
            # Just pick the first link
            if links:
                first_link = links[1]
                absolute_link = urljoin(response.url, first_link)
                yield scrapy.Request(url=absolute_link, callback=self.parse_job_details)

    def parse_job_details(self, response):
        """
        Parse job detail page to extract title, location, description, and requirements.
        """

        # Extract title from h1
        title = response.css('h1::text').get(default='N/A').strip()

        # Extract location from li with class "location"
        # It's inside a span tag
        location = response.css('li.location span::text').get()
        location = location.strip() if location else 'N/A'

        # Extract description and requirements from div.description
        description_div = response.css('div.description')

        # Primary Attempt: Using ul elements
        description_ul = description_div.css('ul:nth-of-type(1) li::text').getall()
        requirements_ul = description_div.css('ul:nth-of-type(2) li::text').getall()

        description_lines = [d.strip() for d in description_ul if d.strip()]
        requirements_lines = [r.strip() for r in requirements_ul if r.strip()]

        if not description_ul and not requirements_ul:
            # Alternative path: No ul found, so we rely on p tags.
            p_texts = description_div.css('p::text').getall()
            p_texts = [p.strip() for p in p_texts if p.strip()]

            # First p text = description (if exists)
            description = p_texts[0] if len(p_texts) >= 1 else 'N/A'

            # 4th, 5th, and 6th p tags are requirements if they exist
            # Indexing: p_texts is zero-based, so 4th p is p_texts[3], 5th is p_texts[4], 6th is p_texts[5]
            requirements_from_p = []
            if len(p_texts) >= 4:
                requirements_from_p.append(p_texts[3])  # 4th p
            if len(p_texts) >= 5:
                requirements_from_p.append(p_texts[4])  # 5th p
            if len(p_texts) >= 6:
                requirements_from_p.append(p_texts[5])  # 6th p

            # If requirements_from_p is empty after extraction, consider it None
            requirements = requirements_from_p if requirements_from_p else None
        else:
            # Primary path succeeded
            # If we got ul-based description and requirements
            description = description_lines if description_lines else 'N/A'
            requirements = requirements_lines if requirements_lines else None

        yield {
            'Company': 'Dubizzle Labs',
            'Title': title,
            'Location': location,
            'Description': description,    # description can be a list (from ul) or a string (from first p)
            'Requirements': requirements,  # can be a list or None
            'URL': response.url
        }
