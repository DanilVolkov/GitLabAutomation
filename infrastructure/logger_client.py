import sys
from pathlib import Path

from loguru import logger


class Logger:
    def __init__(
        self, path, level, rotation, encoding, retention, compression
    ):
        logger.remove()

        logger.add(
            sys.stdout,
            level='INFO',
            filter=lambda record: record['level'].name == 'INFO',
            format='{message}',
            colorize=True,
        )

        if level != 'INFO':
            logger.add(
                sys.stderr,
                level=level,
                filter=lambda record: record['level'].name != 'INFO',
                colorize=True,
                format="<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"
            )

        log_dir = Path(path).parent
        log_dir.mkdir(parents=True, exist_ok=True)

        logger.add(
            path,
            level=level,
            rotation=rotation,
            encoding=encoding,
            retention=retention,
            compression=compression,
        )

    @staticmethod
    def info(msg: str = ''):
        logger.opt(colors=True).info(msg)
