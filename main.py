import sys
from datetime import timedelta
from time import monotonic, sleep

import requests
from dotenv import load_dotenv
from envparse import env
from loguru import logger
from requests.auth import HTTPBasicAuth

if __name__ == "__main__":
    load_dotenv()
    URL = env.str("URL")
    CHECK_INTERVAL = env.int("CHECK_INTERVAL")
    AUTH_LOGIN = env.str("AUTH_LOGIN", default="")
    AUTH_PASSWORD = env.str("AUTH_PASSWORD", default="")

    downtime_start = None

    logger.info(f"Начало мониторинга: {URL}")

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }

    try:
        while True:
            try:
                if AUTH_LOGIN and AUTH_PASSWORD:
                    response = requests.get(
                        URL,
                        headers=headers,
                        timeout=CHECK_INTERVAL,
                        auth=HTTPBasicAuth(AUTH_LOGIN, AUTH_PASSWORD),
                    )
                else:
                    response = requests.get(
                        URL,
                        headers=headers,
                        timeout=CHECK_INTERVAL,
                    )
                response.raise_for_status()

                if downtime_start is not None:
                    duration = monotonic() - downtime_start
                    logger.success(
                        f"Ресурс восстановлен! Недоступность длилась: {timedelta(seconds=duration)}"
                    )
                    downtime_start = None
                else:
                    logger.debug("Ресурс доступен")
            except (
                requests.HTTPError,
                requests.ConnectionError,
                requests.Timeout,
                requests.TooManyRedirects,
                requests.ConnectTimeout,
            ) as e:
                status_code = getattr(getattr(e, "response", None), "status_code", "N/A")

                if downtime_start is None:
                    downtime_start = monotonic()
                    logger.error(f"Начался отсчет простоя, {status_code=}")

            sleep(CHECK_INTERVAL)
    except KeyboardInterrupt:
        try:
            duration = monotonic() - downtime_start  # type: ignore
        except TypeError:
            duration = 0
        logger.info(f"Завершение мониторинга с простоем: {duration}")
        sys.exit(0)
