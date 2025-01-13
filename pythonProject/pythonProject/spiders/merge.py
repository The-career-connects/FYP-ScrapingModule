## List your spider names here
#SPIDERS = ['tenpearls_spider', 'arhamsoft_spider', 'confiz_spider', 'conradlabs_spider', 'devsinc_spider', 'dubizzle_spider', 'educative_spider', 'i2ci_spider', 'motive_jobs', 'soliton_spider']
import os
import subprocess
import pandas as pd

# List your spider names here
SPIDERS = ['tenpearls_spider', 'arhamsoft_spider', 'confiz_spider', 'conradlabs_spider', 'devsinc_spider', 'dubizzle_spider', 'educative_spider', 'i2ci_spider', 'motive_jobs', 'soliton_spider']

# Temporary folder to store individual spider outputs
TEMP_FOLDER = "temp_outputs"
COMBINED_OUTPUT_FILE = "CsvFiles/combined_output.csv"


def run_spiders():
    # Create temporary folder if not exists
    if not os.path.exists(TEMP_FOLDER):
        os.makedirs(TEMP_FOLDER)

    for spider in SPIDERS:
        output_file = os.path.join(TEMP_FOLDER, f"{spider}.csv")
        print(f"Running {spider}...")
        # Run each spider and save output to a temporary CSV file
        subprocess.run(
            ["scrapy", "crawl", spider, "-o", output_file],
            check=True
        )
        print(f"Output of {spider} saved to {output_file}.")


def merge_csv_files():
    combined_data = []

    # Read each spider's CSV output and append to the combined list
    for spider in SPIDERS:
        output_file = os.path.join(TEMP_FOLDER, f"{spider}.csv")
        df = pd.read_csv(output_file)
        combined_data.append(df)

    # Combine all data into a single DataFrame
    combined_df = pd.concat(combined_data, ignore_index=True)

    # Save the combined DataFrame to a single CSV file
    combined_df.to_csv(COMBINED_OUTPUT_FILE, index=False)
    print(f"Combined data saved to {COMBINED_OUTPUT_FILE}.")


if __name__ == "__main__":
    run_spiders()
    merge_csv_files()
