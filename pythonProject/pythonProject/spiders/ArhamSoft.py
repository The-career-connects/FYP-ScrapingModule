import scrapy

class ArhamSoftSpider(scrapy.Spider):
    name = "arhamsoft_spider"
    allowed_domains = ["arhamsoft.com"]
    start_urls = ["https://www.arhamsoft.com/career#positions"]

    def parse(self, response):
        """
        Scrape job postings directly from the base URL.
        All job info is within <div class="tro-wrap">.
        """
        job_divs = response.css('div.tro-wrap')

        self.logger.info(f"Found {len(job_divs)} job divs on the page.")

        for job_div in job_divs:
            # 1. Company name is constant for each job
            company = "ArhamSoft"

            # 2. Title: in h4
            title = job_div.css('h4::text').get(default='N/A').strip()

            # 3. Location: default is "Lahore" per your requirement
            location = "Lahore"

            # 4. Description: from <p> (assuming a single <p> per job)
            description_raw = job_div.css('p::text').getall()
            # If multiple lines appear in that <p>, we can join them
            # Otherwise, if it's always a single line, we can just get the first
            description_text = " ".join([d.strip() for d in description_raw if d.strip()])

            # 5. Requirements: in <ul> with multiple <li>, each containing requirement text
            requirements_lis = job_div.css('ul li::text').getall()
            requirements = [r.strip() for r in requirements_lis if r.strip()]

            # 6. Apply link: anchor tag in each div whose href is the apply form
            apply_link = job_div.css('a::attr(href)').get()

            yield {
                "Company": company,
                "Title": title,
                "Location": location,
                "Description": description_text,
                "Requirements": requirements,
                "URL": apply_link,
            }
