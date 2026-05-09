import logging

from dotenv import load_dotenv

from atlas.error import MissingAPIKeyError
from atlas.guide import AtlasGuide
from atlas.logging_config import setup_logging

load_dotenv()
setup_logging()

logger = logging.getLogger(__name__)

def main():
    try:
        atlas = AtlasGuide()
    except MissingAPIKeyError as e:
        logger.error(e)
        return

    atlas.run_chat()


if __name__ == "__main__":
    main()
