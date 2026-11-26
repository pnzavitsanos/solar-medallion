# Import Path for filesystem paths and requests for HTTP calls.
from pathlib import Path

import requests


# Choose the Mendeley dataset and version.
DATASET_ID = "4zgsckxpdy"
VERSION = 2

# Go three levels up from the script file, then build the destination path.
ROOT = Path(__file__).resolve().parents[2]
TARGET_DIR = ROOT / "data" / "raw" / f"v{VERSION}"

# Build the URL that lists the files in this dataset version's root folder.
API_URL = (
    f"https://data.mendeley.com/public-api/datasets/"
    f"{DATASET_ID}/files?folder_id=root&version={VERSION}"
)


def main():
    # Create the destination folder and any missing parent folders.
    TARGET_DIR.mkdir(parents=True, exist_ok=True)

    # Fetch the file listing and parse its JSON into a list of dictionaries.
    files = requests.get(API_URL).json()
    print(f"Found {len(files)} file entries")

    # Visit each file entry in the order Mendeley returned it.
    for file in files:
        filename = file["filename"]
        expected_size = file["size"]
        local_path = TARGET_DIR / filename

        # Reuse the local copy if it exists and its byte count matches.
        if local_path.exists() and local_path.stat().st_size == expected_size:
            print(f"Skipping {filename}: already on disk with the expected size")
            continue

        # Request the file itself. An HTTP error stops the script.
        download_url = file["content_details"]["download_url"]
        response = requests.get(download_url)
        response.raise_for_status()

        # Count the bytes received and compare with the size from the listing.
        downloaded_bytes = response.content
        actual_size = len(downloaded_bytes)

        # Report a mismatch to the console and move on without opening the file.
        if actual_size != expected_size:
            print(
                f"Size mismatch for {filename}: "
                f"expected {expected_size} bytes, got {actual_size}"
            )
            continue

        # Open the destination in binary write mode once the byte count matches.
        # The with block closes the file automatically.
        with open(local_path, "wb") as f:
            f.write(downloaded_bytes)

        # Report the number of bytes received and written.
        print(f"Downloaded {filename} ({actual_size} bytes)")


# Run main() when this script is executed directly.
if __name__ == "__main__":
    main()