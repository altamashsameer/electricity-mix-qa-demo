# Electricity generation mix QA

A small Python portfolio project that validates quarter-hour generation data and makes missing coverage visible in a local report. The fixture is entirely fictional, not an official grid or SMARD dataset. Development was AI-assisted.

![Dashboard preview showing four complete days and two incomplete days](dashboard-example.png)

## Run locally

Python 3.10 or later; no dependencies besides the standard library.

```sh
python -m unittest -v
python report.py fixture.csv dashboard.html
```

Open `dashboard.html` in a browser. The report is generated locally; there is no live feed or hosted dashboard.

## CSV input checks

The importer reads UTF-8 (including files with a byte-order mark). It accepts the four headers below in any order. Column names must be exact and unique, and the file must have at least one data record.

```csv
interval_start_utc,wind_mwh,solar_mwh,other_mwh
2026-04-06T00:00:00+00:00,42,0,37
```

This one-line example is fictional and represents only 1 of 96 intervals. The dashboard keeps the day visible but withholds the total and share. A structural or measurement error stops the command with a message on stderr and leaves any existing report untouched. CSV records are numbered from 1, with the header counted as the first record.

## Reporting contract

- Inputs are quarter-hour interval starts in UTC, with wind, solar and other generation in **MWh per interval**. MWh can be summed directly; an average MW input would need conversion first.
- Reject duplicate or off-grid timestamps and missing, nonfinite or negative measurements. A reported zero is valid.
- A UTC day needs 96 intervals. An incomplete day, including a completely absent day within the observed date range, stays visible but has no published total or share. A zero-generation complete day has an undefined share.
- Renewable share in this fixture is `sum(wind + solar) / sum(wind + solar + other)`. It is a share of generation, not consumption. The model does not estimate imports, emissions, or prices.

Potential next step: use an explicit adapter to import [SMARD market data exports](https://www.smard.de/en/downloadcenter/download-market-data), align date, timezone and unit conventions, and document the source and licensing before publishing real results. This repository does not implement a SMARD adapter.
