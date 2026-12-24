"""Dia do expediente: começa às DAY_START_HOUR e vai até a mesma hora do dia seguinte."""
from datetime import date, datetime, time, timedelta
from app.config import DAY_START_HOUR

def business_date(moment=None) -> date:
    return ((moment or datetime.now()) - timedelta(hours=DAY_START_HOUR)).date()

def day_start(day=None) -> datetime:
    return datetime.combine(day or business_date(), time(DAY_START_HOUR))
