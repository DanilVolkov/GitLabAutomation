import sys
from pathlib import Path

from loguru import logger


def init_logging(path, level, rotation, encoding, retention, compression):
    # Удаляем стандартный обработчик
    logger.remove()

    # Добавляем вывод логов в консоль с цветами
    # logger.add(
    #     sys.stderr,
    #     level=level,
    #     colorize=True,
    # )

    log_dir = Path(path).parent
    log_dir.mkdir(parents=True, exist_ok=True)

    # Добавляем запись логов в файл
    logger.add(
        path,
        level=level,
        rotation=rotation,
        encoding=encoding,
        retention=retention,
        compression=compression,
    )
