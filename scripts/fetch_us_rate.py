import urllib.request, json, datetime

p1 = int(datetime.datetime(1999, 1, 1, tzinfo=datetime.timezone.utc).timestamp())
p2 = int(datetime.datetime(2026, 2, 2, tzinfo=datetime.timezone.utc).timestamp())
url = f"https://query1.finance.yahoo.com/v8/finance/chart/%5EIRX?period1={p1}&period2={p2}&interval=1mo"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=15) as r:
    d = json.loads(r.read().decode())

res = d['chart']['result'][0]
ts = res['timestamp']
cs = res['indicators']['quote'][0]['close']
by_ym = {}
for t, c in zip(ts, cs):
    if c is None:
        continue
    ym = datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime('%Y-%m')
    if '1999-01' <= ym <= '2026-01':
        by_ym[ym] = max(0.0, round(float(c), 2))

# Build exact 325-month consecutive array 1999-01 .. 2026-01
rates = []
y, m = 1999, 1
last_r = 4.36
missing = []
while (y, m) <= (2026, 1):
    ym = f"{y:04d}-{m:02d}"
    if ym in by_ym:
        last_r = by_ym[ym]
    else:
        missing.append(ym)
    rates.append(last_r)
    m += 1
    if m > 12:
        m = 1
        y += 1

print(f"Total months: {len(rates)}, missing filled: {missing}")
print(f"Min rate: {min(rates)}%, Max rate: {max(rates)}%, Avg rate: {sum(rates)/len(rates):.2f}%")

# Print yearly average rates and simulate 10,000/yr deposit (1999..2025 -> end 2026-01)
bal = 0.0
cost = 0.0
cfs = []
y, m = 1999, 1
for i, r in enumerate(rates):
    if m == 1 and y <= 2025:
        bal += 10000.0
        cost += 10000.0
        cfs.append((datetime.date(y, 1, 2), -10000.0))
    bal *= (1.0 + (r / 100.0) / 12.0)
    if m == 12:
        yr_avg = sum(rates[i-11:i+1]) / 12.0
        print(f"  {y}: avgRate={yr_avg:5.2f}% | Cost={cost:8,.0f} | Bal={bal:10,.0f} | Int={bal-cost:9,.0f}")
    m += 1
    if m > 12:
        m = 1
        y += 1

# XIRR at 2026-01-30
end_d = datetime.date(2026, 1, 30)
cfs.append((end_d, bal))
t0 = cfs[0][0]
days = [(d - t0).days / 365.25 for d, _ in cfs]
amts = [a for _, a in cfs]
lo, hi = -0.5, 1.0
for _ in range(80):
    mid = (lo + hi) / 2
    npv = sum(a / ((1 + mid) ** t) for a, t in zip(amts, days))
    if npv > 0: lo = mid
    else: hi = mid
irr = (lo + hi) / 2

print(f"\n=== US Benchmark Rate Deposit (^IRX 3M T-Bill, 1999–2025 -> 2026-01-30) ===")
print(f"  Cost: {cost:,.0f} | Final: {bal:,.0f} | Interest Earned: {bal - cost:,.0f} | TotalRet: {(bal/cost - 1)*100:+.2f}% | XIRR: {irr*100:+.2f}%")

with open('/home/antigravity/stock-backtest/data/us_rate.json', 'w') as f:
    json.dump({'symbol': '^IRX', 'name': '美國 3 個月期國庫券基準利率 (US 3M T-Bill)', 'startYM': '1999-01', 'rates': rates}, f, ensure_ascii=False, separators=(',', ':'))
print("Saved us_rate.json")
