import argparse
import logging.config
import sys
from os.path import join

import pytesseract
from dotenv import load_dotenv
from kf_logger_python.config import base_config

from src.modules.config_loader import ConfigLoader
from src.modules.tsg_runner import TSGRunner
from src.utils.logger_extra_config import extra_config

config = ConfigLoader.load_config()
src_path = ConfigLoader.get_src_path()
load_dotenv(join(src_path, '.env'))

base_config["loggers"] = {**base_config["loggers"], **extra_config}

logging.config.dictConfig(base_config)
logger = logging.getLogger("main")
pytesseract.pytesseract.tesseract_cmd = config["tesseract"]["TESSERACT_CMD"]


def run_tsg(write_files: bool = False):
    """
    Function to run the TSG process.
    :param write_files: If True, writes the results to the smb server.
    """
    tsg_runner = TSGRunner()
    tsg_runner.run_tsg(write=write_files)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--write_files",
        action="store_true",
        help="If set, writes the results to the server.",
    )
    try:
        args = parser.parse_args()
        run_tsg(write_files=args.write_files)
    except Exception as e:
        import traceback

        logger.error(traceback.format_exc())
        logger.error(f"Error running TSG: {e}")
        sys.exit(1)
