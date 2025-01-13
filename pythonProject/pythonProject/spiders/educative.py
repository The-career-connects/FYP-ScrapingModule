import scrapy
from urllib.parse import urljoin

class EducativeSpider(scrapy.Spider):
    name = "educative_spider"
    allowed_domains = ["jobs.lever.co"]
    start_urls = ['https://jobs.lever.co/educative']

    def parse(self, response):
        # Extract all job links
        links = response.css('a.posting-title::attr(href)').getall()
        for link in links:
            absolute_link = link
            yield scrapy.Request(url=absolute_link, callback=self.parse_job_details)

    def parse_job_details(self, response):
        # Extract title
        title = response.css('h2::text').get(default='N/A').strip()
        print(title)
        # Extract location: first li under ul.list-inline.list-job-specifics
        location = response.css('div.location::text').get(default='N/A')
        if location:
            location = location.strip()
        else:
            location = 'N/A'
        print(location)

        # Initialize description and requirements
        description = 'N/A'
        requirements = []

        # **Primary Structure:**
        # <div class="section page-centered">
        #     <div>
        #         <span style="font-size: 12pt;">Description</span>
        #     </div>
        #     <div>
        #         <span style="font-size: 12pt;">Requirements</span>
        #         <!-- Next 7 divs/spans contain requirements -->
        #         <div></div>
        #         ...
        #     </div>
        # </div>

        # **Alternative Structure:**
        # <div class="section page-centered">
        #     <div>Description directly within div (no span)</div>
        #     <div>Requirements directly within div (no span)
        #         <div></div>
        #         ...
        #     </div>
        # </div>

        main_container = response.css('div.section.page-centered[data-qa="job-description"]')
        print(main_container)
        # Check for the presence of description and requirements spans (Primary Structure)
        description_span = main_container.css('div > div > span[style="font-size: 12pt;"]::text').get()
        requirements_span = main_container.css('div > div + div > span[style="font-size: 12pt;"]::text').get()

        if description_span and requirements_span:
            # **Primary Structure**

            # Extract description
            description = description_span.strip() if description_span.strip() else 'N/A'
            self.logger.debug(f'Primary path: Extracted description: {description}')

            # Extract requirements from the following sibling div
            # Assuming requirements are within the next div after the requirements span
            requirements_container = main_container.css('div > div + div')
            # Extract text from all divs inside the requirements_container
            requirements_blocks = requirements_container.css('div::text').getall()
            requirements = [req.strip() for req in requirements_blocks if req.strip()]
            self.logger.debug(f'Primary path: Extracted requirements: {requirements[:7]}')
            # Limit to next 7 requirements
            requirements = requirements[:7]
        else:
            # **Alternative Structure**

            # Extract description from the first div within main_container
            description_text = main_container.css('div > div::text').get()
            if description_text and description_text.strip():
                description = description_text.strip()
                self.logger.debug(f'Alternative path: Extracted description: {description}')
            else:
                description = 'N/A'
                self.logger.debug('Alternative path: Description not found, set to "N/A".')

            # Extract requirements from the next seven divs after the first div
            # Assuming they are directly under the second div inside main_container
            # and contain the requirements without span tags
            requirements_blocks = main_container.css('div > div:nth-of-type(2) > div::text').getall()
            # Clean and collect non-empty requirements
            requirements = [req.strip() for req in requirements_blocks if req.strip()]
            # Limit to first 7 requirements
            requirements = requirements[:7]
            self.logger.debug(f'Alternative path: Extracted requirements: {requirements}')

            # Handle cases where requirements are empty
        if not requirements:
            requirements = None
            self.logger.debug('No requirements found; setting as None.')

        #     # **Alternative Structure**
        #
        #     # Extract description directly from the first div inside section
        #     description_texts = main_container.css('div > div::text').getall()
        #     description_texts = [text.strip() for text in description_texts if text.strip()]
        #     if description_texts:
        #         description = description_texts[0]
        #         self.logger.debug(f'Alternative path: Extracted description: {description}')
        #     else:
        #         description = 'N/A'
        #         self.logger.debug('Alternative path: Description not found.')
        #
        #     # Extract requirements directly from the second div inside section
        #     requirements_container = main_container.css('div > div:nth-of-type(2)')
        #     # Extract all divs inside the requirements_container
        #     requirements_blocks = requirements_container.css('div::text').getall()
        #     requirements = [req.strip() for req in requirements_blocks if req.strip()]
        #     self.logger.debug(f'Alternative path: Extracted requirements: {requirements[:7]}')
        #     # Limit to next 7 requirements
        #     requirements = requirements[:7]
        #
        # # Clean description if it's still 'N/A'
        # if not description or description.lower() == 'n/a':
        #     # Attempt to extract description from another possible location
        #     alt_description = main_container.css('div.section.page-centered > div::text').get()
        #     if alt_description:
        #         description = alt_description.strip()
        #         self.logger.debug(f'Fallback path: Extracted description: {description}')
        #     else:
        #         description = 'N/A'
        #         self.logger.debug('Fallback path: Description not found.')
        #
        # # Clean requirements: remove empty strings and duplicates
        # requirements = list(dict.fromkeys([req for req in requirements if req]))
        # if not requirements:
        #     requirements = None
        #     self.logger.debug('No requirements found; setting as None.')

        yield {
            'Company': 'Educative',
            'Title': title,
            'Location': location,
            'Description': description,
            'Requirements': requirements,
            'URL': response.url
        }