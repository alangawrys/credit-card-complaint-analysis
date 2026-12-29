from pathlib import Path
import re
import zipfile
import requests

ARCHIVE_PAGE = ("https://www.consumerfinance.gov/foia-requests/foia-electronic-reading-room/"
                "cfpb-consumer-complaint-database-narratives-archive/")
FILE_HOST = "https://files.consumerfinance.gov"
FIRST_FILE = 5 # file 5 = September 2023 through March 2024 (after the August 2023 form change)
HEADERS = {"User-Agent": "Mozilla/5.0 (student portfolio project)"}

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = REPO_ROOT / "data" / "raw"


def find_zip_links():
    page = requests.get(ARCHIVE_PAGE, headers=HEADERS, timeout=60)
    page.raise_for_status()
    paths = set(re.findall(r'(/f/documents/CCDB_Export_\d+_[A-Za-z0-9_]+\.zip)', page.text))
    links = []

    for path in paths:
        number = int(re.search(r"CCDB_Export_(\d+)_", path).group(1))
        if number >= FIRST_FILE:
            links.append((number, FILE_HOST + path))

    return sorted(links)


def download(url, dest):
    with requests.get(url, headers=HEADERS, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=1_000_000):
                f.write(chunk)
                
    if not zipfile.is_zipfile(dest):
        dest.unlink()
        raise ValueError(f"{url} did not return a valid zip file")


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    links = find_zip_links()
    print(f"Found {len(links)} files from number {FIRST_FILE} onward")

    for number, url in links:
        dest = RAW_DIR / url.rsplit("/", 1)[1]
        if dest.exists():
            print(f"{number:>2}  already downloaded  {dest.name}")
            continue
        download(url, dest)
        size_mb = dest.stat().st_size / 1_000_000
        print(f"{number:>2}  downloaded {size_mb:6.1f} MB  {dest.name}")


if __name__ == "__main__":
    main()