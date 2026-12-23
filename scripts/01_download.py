# download and unzip FAERS quarterly files for the date range specified in config.yaml

# import libraries
import sys
import urllib.error
import urllib.request
import zipfile
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.config import load_config
from src.quarters import quarter_range

URL_TEMPLATE = "https://fis.fda.gov/content/Exports/faers_ascii_{quarter}.zip"

# download and unzip data from one quarter
def download_quarter(quarter, raw_dir):
    out_dir = raw_dir / quarter
    zip_path = raw_dir / f"faers_ascii_{quarter}.zip"

    # skip if this quarter is already unzipped
    if out_dir.exists():
        return "skipped"

    # download the zip file if we don't have it already
    if not zip_path.exists():
        url = URL_TEMPLATE.format(quarter=quarter)
        print(f"  downloading {url}")
        try:
            urllib.request.urlretrieve(url, zip_path)
        except urllib.error.HTTPError as err:
            if err.code == 404:
                return "missing"
            raise

    # unzip data into new folder
    print(f"  unzipping {zip_path.name}")
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(out_dir)
    return "done"


def main():
    config = load_config()
    raw_dir = config["paths"]["raw_dir"]
    raw_dir.mkdir(parents=True, exist_ok=True)

    quarters = quarter_range(config["start_quarter"], config["end_quarter"])

    results = {"done": [], "skipped": [], "missing": [], "failed": []}
    for quarter in quarters:
        print(f"[{quarter}]")
        try:
            status = download_quarter(quarter, raw_dir)
        except Exception as exc:
            print(f"  error: {exc}")
            status = "failed"
        results[status].append(quarter)

    print("\nSummary")
    for status, items in results.items():
        print(f"  {status}: {len(items)} {items}")


if __name__ == "__main__":
    main()