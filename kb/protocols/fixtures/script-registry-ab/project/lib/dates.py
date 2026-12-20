"""Date helpers: parse ISO dates, ISO week number, month key."""
import datetime


def parse(s):
    return datetime.date.fromisoformat(s)


def week(s):
    return parse(s).isocalendar()[1]


def month(s):
    return s[:7]
