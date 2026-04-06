from __future__ import annotations

import logging
from pathlib import Path

INPUT_FILE = Path("data/london_transport_daily.csv")

def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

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
    
    logging.info("Input file exists and is not empty: %s", file_path)
    
    return file_path

def main() -> None:
    configure_logging()
    checked_file = check_input_file(INPUT_FILE)
    logging.info("Pipeline can continue with the file: %s", checked_file)
    
    if __name__ =="__main__":
        main()



    

     


