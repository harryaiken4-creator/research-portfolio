"""Reproduce Ford inventory stress scenarios and the website SVG chart.

Run: python research/ford_inventory_stress.py
Python 3 standard library only. Inputs: ford_inventory_inputs.csv.
All figures in USD billions. Shocks are hypothetical, not forecasts.
Assume all incremental inventory is cash-funded, other cash flows unchanged.
Company cash includes marketable securities and restricted cash; the target
is a management objective, not a covenant or minimum liquidity requirement.
"""
import csv
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
with (HERE / 'ford_inventory_inputs.csv').open(newline='') as f:
    inputs = {r['metric']: D(r['value']) for r in csv.DictReader(f)}

inventory = inputs['inventory']
cash = inputs['company_cash']
target = inputs['cash_target']
cushion = cash - target
assert cushion > 0
rows = []
for shock in (0, 5, 10, 20, 30):
    added = inventory * D(shock) / 100
    remaining = cash - added
    consumed = 100 * added / cushion
    rows.append((shock, added, remaining, remaining - target, consumed))

with (HERE / 'ford_inventory_scenarios.csv').open('w', newline='') as f:
    writer = csv.writer(f, lineterminator='\n')
    writer.writerow(['inventory_increase_pct', 'incremental_inventory_usd_bn',
                     'remaining_company_cash_usd_bn', 'cash_above_target_usd_bn',
                     'initial_cash_cushion_consumed_pct'])
    for shock, added, remaining, above, consumed in rows:
        writer.writerow([shock, f'{added:.4f}', f'{remaining:.4f}',
                         f'{above:.4f}', f'{consumed:.2f}'])

# Draw a compact vector chart directly in SVG, using the calculated rows.
# Standard library only; no plotting package or external data service required.
parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 420" role="img" aria-labelledby="title desc" font-family="system-ui,sans-serif">',
         '<title id="title">Ford: company cash under inventory expansion</title>',
         '<desc id="desc">Cash decreases from $25.3bn to $20.4bn under a 30% inventory shock; the management cash target is $20bn.</desc>',
         '<rect width="760" height="420" fill="white"/>',
         '<text x="32" y="35" font-size="22" font-weight="600" fill="#192b36">The working-capital cost of resilience</text>',
         '<text x="32" y="61" font-size="15" fill="#667085">Ford company cash (US$bn) | 30 September 2026</text>']
for tick in range(0, 31, 5):
    y = 330 - tick * 8
    parts.append(f'<path d="M65 {y}H735" stroke="#e2e8ec"/><text x="55" y="{y+5}" text-anchor="end" font-size="13" fill="#667085">{tick}</text>')
for i, (shock, _, remaining, _, _) in enumerate(rows):
    x = 96 + i * 132
    y = 330 - float(remaining) * 8
    label = 'Reported' if shock == 0 else f'+{shock}%'
    parts.append(f'<rect x="{x}" y="{y:.2f}" width="84" height="{330-y:.2f}" fill="#456a70"/><text x="{x+42}" y="{y-10:.2f}" text-anchor="middle" font-size="17" font-weight="600" fill="#192b36">{remaining:.1f}</text><text x="{x+42}" y="354" text-anchor="middle" font-size="15" fill="#192b36">{label}</text>')
y_target = 330 - float(target) * 8
parts += [f'<path d="M65 {y_target:.2f}H735" stroke="#a36a30" stroke-width="2" stroke-dasharray="6 5"/>',
          f'<text x="735" y="382" text-anchor="end" font-size="14" fill="#a36a30">Dashed line: ${target:.0f}bn management cash target</text>',
          '<text x="65" y="404" font-size="12" fill="#667085">Inventory increases are illustrative; all additional inventory is cash-funded.</text>', '</svg>']
assets = HERE.parent / 'assets'
assets.mkdir(exist_ok=True)
(assets / 'ford_inventory_stress.svg').write_text('\n'.join(parts) + '\n', encoding='utf-8')
print('Created scenario CSV and SVG chart.')
