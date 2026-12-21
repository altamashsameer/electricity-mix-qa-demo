"""Validate fictional quarter-hour generation and aggregate complete UTC days."""
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

SOURCES = ('wind', 'solar', 'other')


def results(rows):
    days = {}
    for row in rows:
        stamp = datetime.fromisoformat(row['interval_start_utc'])
        if stamp.utcoffset() != timedelta(0) or stamp.minute % 15 or stamp.second or stamp.microsecond:
            raise ValueError('Expected a quarter-hour timestamp with UTC offset +00:00')
        stamp = stamp.astimezone(timezone.utc)
        day = days.setdefault(stamp.date(), {})
        if stamp in day:
            raise ValueError(f'Duplicate interval: {stamp.isoformat()}')
        try:
            amounts = tuple(Decimal(row[f'{source}_mwh']) for source in SOURCES)
        except InvalidOperation as exc:
            raise ValueError('Expected decimal MWh for each source') from exc
        if any(not x.is_finite() or x < 0 for x in amounts):
            raise ValueError('Generation must be finite and nonnegative')
        day[stamp] = amounts
    if not days:
        return []
    output = []
    current, end = min(days), max(days)
    while current <= end:
        intervals = days.get(current, {})
        total = renewable = share = None
        if len(intervals) == 96:
            total = sum(sum(v) for v in intervals.values())
            renewable = sum(v[0] + v[1] for v in intervals.values())
            share = round(100 * renewable / total, 1) if total else None
        output.append(dict(day=current, coverage=len(intervals), total=total, renewable=renewable, share=share))
        current += timedelta(days=1)
    return output


def load(path):
    with Path(path).open(encoding='utf-8', newline='') as f:
        return results(csv.DictReader(f))
