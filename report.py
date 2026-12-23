"""Render a local HTML report; uses only the Python standard library."""
import argparse
import csv
from pathlib import Path
from mix import load


def render(days):
    table = []
    for d in days:
        complete = d['coverage'] == 96
        coverage = f"{d['coverage']}/96"
        total = f"{d['total']:,.1f}" if complete else 'Not reported'
        share = 'Not reported' if not complete else 'Undefined' if d['share'] is None else f"{d['share']:.1f}%"
        bar = f'<meter min="0" max="100" value="{d["share"]}"></meter> ' if d['share'] is not None else ''
        cls = ' class="partial"' if not complete else ''
        table.append(f'<tr{cls}><th scope="row">{d["day"]}</th><td>{coverage}</td><td>{total}</td><td>{bar}{share}</td></tr>')
    complete_days = sum(d['coverage'] == 96 for d in days)
    return f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Electricity generation mix QA</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#eef3f7;color:#132934;font:16px/1.5 system-ui,sans-serif}}main{{max-width:960px;margin:auto;padding:clamp(12px,4vw,44px)}}header{{background:#12354a;color:white;border-radius:17px;padding:clamp(18px,4vw,36px)}}h1{{line-height:1.08;font-size:clamp(1.8rem,6vw,3rem);margin:.25em 0}}p{{margin:.4em 0}}.badge{{font-weight:700;color:#12354a;background:#d7eceb;padding:4px 8px;border-radius:5px}}section{{margin-top:16px;background:white;border:1px solid #d8e2e9;padding:clamp(9px,2.5vw,24px);border-radius:13px}}h2{{margin:.2em 0}}table{{border-collapse:collapse;width:100%;font-size:clamp(.72rem,2.9vw,.94rem)}}th,td{{text-align:right;padding:10px 4px;border-bottom:1px solid #d7e2e8}}th:first-child{{text-align:left;white-space:nowrap}}.partial{{background:#fff5e0}}meter{{width:clamp(27px,8vw,90px);height:.8em;accent-color:#146d62}}footer{{padding-top:15px;font-size:.85rem}}
</style><main><header><span class="badge">FICTIONAL DATA</span><h1>Electricity generation mix QA</h1><p>Which days have enough data to report a renewable share?</p></header>
<section><h2>{complete_days} of {len(days)} days fully reported</h2><p>UTC days require all 96 quarter-hour intervals. Incomplete days are retained and flagged; their totals and shares are withheld.</p></section>
<section><h2>Daily generation</h2><table><thead><tr><th scope="col">UTC date</th><th scope="col">Intervals</th><th scope="col">Total MWh</th><th scope="col">Renewable share</th></tr></thead><tbody>{''.join(table)}</tbody></table></section>
<footer>Wind plus solar divided by total generation. Demonstration only, no official market data. AI-assisted.</footer></main></html>'''


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv')
    parser.add_argument('output')
    args = parser.parse_args()
    try:
        html = render(load(args.csv))
        Path(args.output).write_text(html, encoding='utf-8')
    except (ValueError, csv.Error, OSError) as exc:
        parser.exit(2, f'{parser.prog}: {exc}\n')
