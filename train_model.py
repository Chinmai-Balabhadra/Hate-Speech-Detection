"""Root training entrypoint for the production classical NLP model."""

from __future__ import annotations

import logging
from training.train import run_training

LOGGER = logging.getLogger(__name__)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    run_training()


if __name__ == "__main__":
    main()
