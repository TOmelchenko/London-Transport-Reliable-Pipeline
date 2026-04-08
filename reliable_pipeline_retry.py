from __future__ import annotations

import logging
from pathlib import Path
import argparse
import csv
import time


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
    parser.add_argument(
        "--max-attempts",
        type=int,
        default=3,
        help="Max number of attempt to check the input file"
    )
    parser.add_argument(
        "--wait-seconds",
        type=int,
        default=5,
        help="The seconds to wait between retry attempts"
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

def wait_for_file(file_path: Path, max_attempts: int, wait_seconds: int) -> None:
    for attempt in range(1, max_attempts + 1): # range(1, 4): 1, 2, 3
        logging.info("Attempt %s/%s: checking file %s", attempt, max_attempts, file_path)

        if file_path.exists() and file_path.stat().st_size > 0:
            logging.info("File is available and not empty: %s",file_path)
            return file_path
        
        if attempt < max_attempts:
            logging.warning(
                "File is not ready yet." \
                "Waiting %s seconds before  retrying.",
                wait_seconds
            )
            time.sleep(wait_seconds)

    message  = (
        f"File was not ready after {max_attempts} attempts: {file_path}"
    )
    logging.error(message)    
    raise FileNotFoundError(message)   


def main() -> None:
    configure_logging()
    args = parse_args()

    #checked_file = check_input_file(args.input)
    ready_file = wait_for_file(
        file_path=args.input,
        max_attempts=args.max_attempts,
        wait_seconds=args.wait_seconds
    )

    validate_required_columns(ready_file, REQUIRED_COLUMNS)
    
    logging.info("Pipeline can continue with file: %s", ready_file)

if __name__=="__main__":
    main()