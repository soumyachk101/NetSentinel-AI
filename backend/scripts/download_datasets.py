"""Download and prepare datasets."""

import argparse
import logging
import sys
from pathlib import Path

logger = logging.getLogger(__name__)

DATASETS = {
    "CIC-IDS2017": "https://www.unb.ca/cic/datasets/ids-2017.html",
    "UNSW-NB15": "https://www.unsw.adfa.edu.au/unsw-canberra-cyber/cybersecurity/unsw-nb15-dataset/",
    "CTU-13": "https://www.stratosphereips.org/datasets-ctu13",
}

README_TEMPLATE = """# Datasets

Source URLs (landing pages; direct CSV download may require manual steps):

{dataset_lines}

## Offline fallback

If downloads fail (offline CI / sandbox), this directory keeps a
`README.md` plus synthetic sample data generated via
`scripts/generate_sample_data.py` so pipelines keep working.
Run: `python scripts/generate_sample_data.py` or re-run this script
offline to regenerate the fallback.
"""


def _fallback_sample(output_dir: Path, name: str) -> Path:
    """Generate synthetic sample data so pipelines work offline."""
    try:
        sys.path.append(str(Path(__file__).resolve().parent.parent))
        from scripts.generate_sample_data import generate_sample_flows

        fallback_path = output_dir / f"{name}_sample.csv"
        generate_sample_flows(output_path=str(fallback_path))
        logger.info("Wrote offline fallback sample to %s.", fallback_path)
        return fallback_path
    except Exception as exc:
        logger.warning("Fallback sample generation failed (%s).", exc)
        return output_dir / f"{name}_sample.csv"


def download_dataset(name: str, url: str, output_dir: str):
    """Attempt to download a dataset; fall back to sample data offline.

    Never raises on network failure — logs clearly and generates a
    synthetic fallback so callers (and CI) keep working.
    """
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    output_path = out_dir / f"{name}.csv"
    logger.info(f"Downloading {name} from {url}...")

    url_is_file = url.lower().endswith(".csv") or url.lower().endswith(".zip")
    try:
        import requests

        resp = requests.get(url, timeout=15, stream=url_is_file)
        resp.raise_for_status()
        content_type = resp.headers.get("Content-Type", "")
        if url_is_file and "text/html" not in content_type:
            with open(output_path, "wb") as f:
                for chunk in resp.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            logger.info(f"Saved to {output_path}")
            return output_path
        # Landing-page URL (HTML): record it, do not pretend we downloaded.
        logger.warning(
            "%s URL is a landing page (%s); direct download not available. "
            "Writing fallback sample data instead.",
            name,
            url,
        )
    except Exception as exc:
        logger.warning(
            "Download of %s failed (%s). Falling back to synthetic sample data.",
            name,
            exc,
        )

    fallback = _fallback_sample(out_dir, name)
    logger.info(f"Saved fallback for {name} to {fallback}")
    return fallback


def write_readme(output_dir: str) -> Path:
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    lines = "\n".join(f"- {name}: {url}" for name, url in DATASETS.items())
    readme = out_dir / "README.md"
    readme.write_text(README_TEMPLATE.format(dataset_lines=lines))
    logger.info("Wrote dataset README to %s.", readme)
    return readme


def main(argv=None):
    parser = argparse.ArgumentParser(description="Download benchmark datasets.")
    parser.add_argument("--output-dir", default="data/raw")
    parser.add_argument(
        "--dataset",
        default=None,
        help=f"Single dataset to fetch (default: all). Choices: {sorted(DATASETS)}",
    )
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
    )
    write_readme(args.output_dir)
    targets = (
        {args.dataset: DATASETS[args.dataset]}
        if args.dataset
        else dict(DATASETS)
    )
    if args.dataset and args.dataset not in DATASETS:
        parser.error(f"Unknown dataset '{args.dataset}'. Choices: {sorted(DATASETS)}")
    results = {}
    for name, url in targets.items():
        results[name] = str(download_dataset(name, url, args.output_dir))
    return results


if __name__ == "__main__":
    main()
