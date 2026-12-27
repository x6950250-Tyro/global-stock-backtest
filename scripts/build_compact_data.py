import json
from collections import defaultdict

with open('/home/antigravity/stock-backtest/scripts/raw_all.json') as f:
    raw = json.load(f)
with open('/home/antigravity/stock-backtest/scripts/csi300_daily.json') as f:
    raw['CN_CSI300'] = json.load(f)

# Major event exact dates to also preserve exact daily points if needed
EVENT_DATES = [
    '1999-09-21', '2000-03-24', '2001-09-11', '2003-04-28', '2004-03-19',
    '2007-10-16', '2008-09-15', '2011-03-11', '2011-08-05', '2012-12-26',
    '2015-06-12', '2018-03-22', '2020-03-19', '2022-02-24', '2023-05-25',
    '2024-08-05', '2025-04-07'
]

compact = {}
for key in ['TW', 'US', 'CN_SSE', 'CN_CSI300', 'JP']:
    rows = raw[key]
    by_yr = defaultdict(list)
    by_ym = {}
    for r in rows:
        yr = int(r['d'][:4])
        ym = r['d'][:7]
        by_yr[yr].append(r)
        by_ym[ym] = r  # last trading day in month

    # Generate consecutive YYYY-MM list from first ym to 2026-01
    start_y, start_m = map(int, rows[0]['d'][:7].split('-'))
    end_y, end_m = 2026, 1
    monthly = []
    y, m = start_y, start_m
    last_c = rows[0]['c']
    while (y, m) <= (end_y, end_m):
        ym = f"{y:04d}-{m:02d}"
        if ym in by_ym:
            last_c = by_ym[ym]['c']
        monthly.append(round(last_c, 2))
        m += 1
        if m > 12:
            m = 1
            y += 1

    # Annual exact daily records: [year, hiDate, hiPrice, loDate, loPrice, firstDate, firstPrice, lastDate, lastPrice]
    annual = []
    for yr in sorted(by_yr.keys()):
        yr_rows = by_yr[yr]
        hi = max(yr_rows, key=lambda x: x['c'])
        lo = min(yr_rows, key=lambda x: x['c'])
        fi = yr_rows[0]
        la = yr_rows[-1]
        annual.append([
            yr,
            hi['d'], hi['c'],
            lo['d'], lo['c'],
            fi['d'], fi['c'],
            la['d'], la['c']
        ])

    compact[key] = {
        'startYM': f"{start_y:04d}-{start_m:02d}",
        'startDate': rows[0]['d'],
        'endDate': rows[-1]['d'],
        'endPrice': rows[-1]['c'],
        'm': monthly,
        'a': annual,
    }

out = json.dumps(compact, separators=(',', ':'))
with open('/home/antigravity/stock-backtest/data/compact_data.json', 'w') as f:
    f.write(out)
print(f"Compact dataset size: {len(out):,} bytes ({len(out)/1024:.1f} KB)")
for k, v in compact.items():
    print(f"  {k}: startYM={v['startYM']}, months={len(v['m'])}, years={len(v['a'])}, end={v['endDate']}@{v['endPrice']}")
