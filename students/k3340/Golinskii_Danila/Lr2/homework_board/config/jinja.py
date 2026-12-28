from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone
from django.utils.formats import date_format
from jinja2 import Environment


def format_date(value, pattern="j E, H:i"):
    return date_format(timezone.localtime(value), pattern)


def environment(**options):
    env = Environment(**options)
    env.globals.update(url=reverse, static=static, now=timezone.now)
    env.filters["date"] = format_date
    return env
