import sys
from datetime import timedelta
from time import monotonic, sleep

import requests
from dotenv import load_dotenv
from envparse import env
from loguru import logger

if __name__ == "__main__":
    load_dotenv()
    URL = env.str("URL")
    CHECK_INTERVAL = env.int("CHECK_INTERVAL")

    downtime_start = None

    logger.info(f"Начало мониторинга: {URL}")

    try:
        while True:
            try:
                response = requests.get(URL, timeout=CHECK_INTERVAL)
                response.raise_for_status()

                if downtime_start is not None:
                    duration = monotonic() - downtime_start
                    logger.success(
                        f"Ресурс восстановлен! Недоступность длилась: {timedelta(seconds=duration)}"
                    )
                    downtime_start = None
                else:
                    logger.debug("Ресурс доступен")
                    pass
            except (
                requests.HTTPError,
                requests.ConnectionError,
                requests.Timeout,
                requests.TooManyRedirects,
                requests.ConnectTimeout,
            ):
                if downtime_start is None:
                    downtime_start = monotonic()
                    logger.error("Начался отсчет простоя")

            sleep(CHECK_INTERVAL)
    except KeyboardInterrupt:
        try:
            duration = monotonic() - downtime_start  # type: ignore
        except TypeError:
            duration = 0
        logger.info(f"Завершение мониторинга с простоем: {duration}")
        sys.exit(0)
