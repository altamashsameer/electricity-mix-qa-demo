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

## Reporting contract

- Inputs are quarter-hour interval starts in UTC, with wind, solar and other generation in **MWh per interval**. MWh can be summed directly; an average MW input would need conversion first.
- Reject duplicate or off-grid timestamps and missing, nonfinite or negative measurements. A reported zero is valid.
- A UTC day needs 96 intervals. An incomplete day, including a completely absent day within the observed date range, stays visible but has no published total or share. A zero-generation complete day has an undefined share.
- Renewable share in this fixture is `sum(wind + solar) / sum(wind + solar + other)`. It is a share of generation, not consumption. The model does not estimate imports, emissions, or prices.

Potential next step: use an explicit adapter to import [SMARD market data exports](https://www.smard.de/en/downloadcenter/download-market-data), align date, timezone and unit conventions, and document the source and licensing before publishing real results. This repository does not implement a SMARD adapter.
