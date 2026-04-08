from __future__ import annotations

import logging
from pathlib import Path
import argparse
import csv


DEFAULT_INPUT_FILE = Path("data/london_transport_daily.csv")
REQUIRED_COLUMNS={
    "station_id",
    "line_name",
    "journey_count",
    "report_date"
}

def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate the London Transport input file before processing."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT_FILE,
        help="Path to the daily input csv file.",
    )
    return parser.parse_args()


def check_input_file(file_path: Path) -> Path:
    logging.info("Checking input file: %s", file_path)

    if not file_path.exists():
        message = f"Input file is not found: {file_path}"
        logging.error(message)
        raise FileNotFoundError(message)
    
    if file_path.stat().st_size == 0:
        message = f"Input file is empty: {file_path}"
        logging.error(message)
        raise ValueError(message)
    
    logging.info("Input file is available and is not empty: %s", file_path)
    return file_path


def read_csv_header(file_path: Path) -> list[str]:
    with file_path.open(mode="r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)

        if reader.fieldnames is None:
            message=f"Could not read CSV header from file: {file_path}"
            logging.error(message)
            raise ValueError(message)
        
        return [column.strip() for column in reader.fieldnames]


def validate_required_columns(file_path: Path, required_columns: set[str]) -> None:
    actual_columns= read_csv_header(file_path)
    actual_columns_set = set(actual_columns) 

    logging.info("Actual columns found: %s", actual_columns)

    missing_columns = required_columns - actual_columns_set

    if missing_columns:
        message= (
            f"Schema validation failed for file: {file_path}."
            f"Missing required columns: {missing_columns}."
            f"Expected at least: {sorted(required_columns)}."
            f"Found: {actual_columns}"
        )
        logging.error(message)
        raise ValueError(message)
    
    logging.info("Schema validation passed for file: %s", file_path)



def main() -> None:
    configure_logging()
    args = parse_args()

    checked_file = check_input_file(args.input)
    validate_required_columns(checked_file, REQUIRED_COLUMNS)
    
    logging.info("Pipeline can continue with file: %s", checked_file)

if __name__=="__main__":
    main()