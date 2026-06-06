"""
Datetime features
"""
from datetime import timedelta as delta
import re
import arrow

from src.utils.enviroment import PRODUCTION
date_regex = re.compile("^(\d{4})(\d{2})(\d{2})$", flags=re.M)

TIME_FORMAT = "YYYYMMDDHHmmss"
HOUR = 60 * 60
DAY = HOUR * 24
MONTH = DAY * 31


def t2i(t):
    return int(t.format(TIME_FORMAT))


def i2t(t):
    return arrow.get(str(t), TIME_FORMAT, tzinfo="UTC")


def now():
    return arrow.utcnow()


def n2i():
    return t2i(now())


def tomorrow():
    return now() + delta(1)


def tomorrow2i():
    return t2i(tomorrow())


def parse_day(date: str):
    return date_regex.search(date)


def timestamp():
    return arrow.utcnow().timestamp()


def nextMonthTs():
    if not PRODUCTION:
        return int(timestamp()) + HOUR
    return int(timestamp()) + MONTH


def n2i_update_day(day: int):
    return t2i(now() + delta(days=float(day)))
