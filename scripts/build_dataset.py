import urllib.request
import urllib.parse
import json
import datetime
from collections import defaultdict

p1_99 = int(datetime.datetime(1999, 1, 1, tzinfo=datetime.timezone.utc).timestamp())
p1_05 = int(datetime.datetime(2005, 1, 1, tzinfo=datetime.timezone.utc).timestamp())
p2 = int(datetime.datetime(2026, 2, 2, tzinfo=datetime.timezone.utc).timestamp())

SOURCES = [
    ('TW', '^TWII', p1_99, '1d'),
    ('US', '^GSPC', p1_99, '1d'),
    ('CN_SSE', '000001.SS', p1_99, '1d'),
    ('CN_CSI300', '000300.SS', p1_05, '1mo'),
    ('JP', '^N225', p1_99, '1d'),
]

raw = {}
for key, sym, p1, iv in SOURCES:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym)}?period1={p1}&period2={p2}&interval={iv}"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=20) as r:
        d = json.loads(r.read().decode())
    res = d['chart']['result'][0]
    ts = res['timestamp']
    q = res['indicators']['quote'][0]
    tz_offset = res['meta'].get('gmtoffset', 0)
    rows = []
    seen = set()
    for t, c, h, l in zip(ts, q['close'], q['high'], q['low']):
        if c is None or c <= 0:
            continue
        dt = datetime.datetime.fromtimestamp(t + tz_offset, datetime.timezone.utc)
        dstr = dt.strftime('%Y-%m-%d')
        if dstr < '1999-01-01' or dstr > '2026-01-31':
            continue
        if dstr in seen:
            continue
        seen.add(dstr)
        # Sanity: high/low sometimes missing or 0 in old Yahoo ticks
        cv = float(c)
        hv = float(h) if (h is not None and h > 0 and h >= cv * 0.5 and h <= cv * 1.5) else cv
        lv = float(l) if (l is not None and l > 0 and l >= cv * 0.5 and l <= cv * 1.5) else cv
        rows.append({'d': dstr, 'c': round(cv, 2), 'h': round(max(hv, cv), 2), 'l': round(min(lv, cv), 2)})
    rows.sort(key=lambda x: x['d'])
    raw[key] = rows

# Inspect annual closing highs/lows & check for anomalies
for key, rows in raw.items():
    print(f"\n=== {key} ({len(rows)} bars: {rows[0]['d']} -> {rows[-1]['d']}) ===")
    by_yr = defaultdict(list)
    for r in rows:
        by_yr[int(r['d'][:4])].append(r)
    for yr in sorted(by_yr.keys()):
        yr_rows = by_yr[yr]
        hi = max(yr_rows, key=lambda x: x['c'])
        lo = min(yr_rows, key=lambda x: x['c'])
        ratio = hi['c'] / lo['c']
        flag = "  <-- CHECK" if ratio > 2.5 else ""
        print(f"  {yr}: n={len(yr_rows):3d} | Lo={lo['c']:9.2f} ({lo['d']}) | Hi={hi['c']:9.2f} ({hi['d']}) | Hi/Lo={ratio:.2f}{flag}")

with open('/home/antigravity/stock-backtest/scripts/raw_all.json', 'w') as f:
    json.dump(raw, f)
