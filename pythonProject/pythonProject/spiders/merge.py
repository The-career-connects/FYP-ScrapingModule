import os
import subprocess
import pandas as pd
import time  # Add this at the top


# List your spider names here
SPIDERS = ['tenpearls_spider', 'arhamsoft_spider', 'confiz_spider', 'conradlabs_spider',
           'devsinc_spider', 'dubizzle_spider', 'educative_spider', 'i2ci_spider',
           'motive_jobs', 'soliton_spider', 'netsol_spider', 'pf_spider',
           'creativeC_spider', 'IceCons_spider', 'carbonteq_spider']

# Temporary folder to store individual spider outputs
TEMP_FOLDER = "temp_outputs"
COMBINED_OUTPUT_FILE = "CsvFiles/combined_output.csv"


def run_spiders():
    # Create temporary folder if it doesn't exist
    if not os.path.exists(TEMP_FOLDER):
        os.makedirs(TEMP_FOLDER)

    for spider in SPIDERS:
        output_file = os.path.join(TEMP_FOLDER, f"{spider}.csv")

        # Remove previous file if it exists
        if os.path.exists(output_file):
            os.remove(output_file)

        print(f"Running {spider}...")
        # Run each spider and overwrite the output file
        subprocess.run(
            ["scrapy", "crawl", spider, "-O", output_file],  # Use -O instead of -o
            check=True
        )
        time.sleep(5)
        print(f"Output of {spider} saved to {output_file}.")


def merge_csv_files():
    combined_data = []

    # Ensure the output directory exists
    output_dir = os.path.dirname(COMBINED_OUTPUT_FILE)
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Read each spider's CSV output and append to the combined list
    for spider in SPIDERS:
        output_file = os.path.join(TEMP_FOLDER, f"{spider}.csv")

        # Check if the file exists and is not empty
        if not os.path.exists(output_file) or os.stat(output_file).st_size == 0:
            print(f"Skipping {output_file}: File is empty or does not exist.")
            continue

        try:
            df = pd.read_csv(output_file)
            if df.empty:
                print(f"Skipping {output_file}: No data found.")
                continue
            combined_data.append(df)
        except Exception as e:
            print(f"Error reading {output_file}: {e}")

    if combined_data:
        combined_df = pd.concat(combined_data, ignore_index=True)
        combined_df.to_csv(COMBINED_OUTPUT_FILE, index=False)
        print(f"Combined data saved to {COMBINED_OUTPUT_FILE}.")
    else:
        print("No valid data found. Combined file not created.")


if __name__ == "__main__":
    run_spiders()
    merge_csv_files()
