import scrapy


class MotiveJobsSpider(scrapy.Spider):
    name = "motive_jobs"
    allowed_domains = ["boards.greenhouse.io"]
    start_urls = ["https://boards.greenhouse.io/gomotive"]

    def parse(self, response):
        # Select all job openings
        openings = response.css("div.opening")

        for opening in openings:
            # Extract location text
            location = opening.css("span.location::text").get(default="").strip()

            # Check if location starts with "Pakistan"
            if location.startswith("Pakistan"):
                # Extract the relative URL from the anchor
                relative_url = opening.css("a::attr(href)").get()

                # Construct the full job detail URL
                job_url = response.urljoin(relative_url)

                # Follow this URL to parse the job details
                yield scrapy.Request(job_url, callback=self.parse_details)

        # -- If there's pagination on the listing page, handle it here --
        # next_page = response.css("a.next_page::attr(href)").get()
        # if next_page:
        #     yield response.follow(next_page, self.parse)

    def parse_details(self, response):
        # Extract the job title
        title = response.css("h1.app-title::text").get(default="").strip()

        # Extract the location
        location = response.css("div.location::text").get(default="").strip()

        # Extract the two ULs under #content (if available)
        #  - The first UL for job description
        #  - The second UL for job requirements
        all_uls = response.css("div#content ul")

        # Fallback if there's no or only one UL
        if len(all_uls) >= 2:
            description_lis = all_uls[0].css("li::text").getall()
            requirements_lis = all_uls[1].css("li::text").getall()
        else:
            # If fewer than 2 ULs are found, handle gracefully
            description_lis = []
            requirements_lis = []

        # Yield (return) a dictionary with the scraped data
        yield {
            'Company': 'Motive',
            "Title": title,
            "Location": location,
            "Description": description_lis,
            "Requirements": requirements_lis,
            "URL": response.url,
        }
