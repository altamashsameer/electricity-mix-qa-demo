"""Validate fictional quarter-hour generation and aggregate complete UTC days."""
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

SOURCES = ('wind', 'solar', 'other')
COLUMNS = ('interval_start_utc', *(f'{source}_mwh' for source in SOURCES))


def results(rows):
    return summarize(collect(rows))


def collect(rows):
    days = {}
    for line, row in enumerate(rows, start=2):
        try:
            add_interval(days, row)
        except (ValueError, TypeError, KeyError) as exc:
            raise ValueError(f'CSV record {line}: {exc}') from exc
    return days


def add_interval(days, row):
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


def summarize(days):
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
        if current == end:
            break
        current += timedelta(days=1)
    return output


def load(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f, strict=True)
        headers = next(reader, [])
        if len(headers) != len(COLUMNS) or set(headers) != set(COLUMNS):
            raise ValueError('CSV header must contain each of: ' + ', '.join(COLUMNS))

        def rows():
            for record in reader:
                if len(record) != len(headers):
                    raise ValueError(f'CSV line {reader.line_num}: expected {len(headers)} fields')
                yield dict(zip(headers, record))

        result = results(rows())
        if not result:
            raise ValueError('CSV contains no data rows')
        return result
