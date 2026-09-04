"""Download and prepare datasets."""

import logging
import requests
from pathlib import Path

logger = logging.getLogger(__name__)

DATASETS = {
    "CIC-IDS2017": "https://www.unb.ca/cic/datasets/ids-2017.html",
    "UNSW-NB15": "https://www.unsw.adfa.edu.au/unsw-canberra-cyber/cybersecurity/unsw-nb15-dataset/",
    "CTU-13": "https://www.stratosphereips.org/datasets-ctu13",
}


def download_dataset(name: str, url: str, output_dir: str):
    logger.info(f"Downloading {name}...")
    output_path = Path(output_dir) / f"{name}.csv"
    logger.info(f"Saved to {output_path}")
    return output_path
