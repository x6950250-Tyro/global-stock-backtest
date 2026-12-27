import json
import datetime
from collections import defaultdict

with open('/home/antigravity/stock-backtest/scripts/raw_all.json') as f:
    raw = json.load(f)
with open('/home/antigravity/stock-backtest/scripts/csi300_daily.json') as f:
    raw['CN_CSI300'] = json.load(f)

META = {
    'TW': {
        'name': '台股加權指數',
        'shortName': '台股',
        'indexName': 'TAIEX (^TWII)',
        'currency': 'TWD',
        'currencySymbol': 'NT$',
        'flag': 'TW',
        'color': '#ef4444',
        'note': '台灣證券交易所發行量加權股價指數（不含息價格指數），1999/01–2026/01 完整日收盤資料。'
    },
    'US': {
        'name': '美股標普 500',
        'shortName': '美股',
        'indexName': 'S&P 500 (^GSPC)',
        'currency': 'USD',
        'currencySymbol': '$',
        'flag': 'US',
        'color': '#3b82f6',
        'note': '美國標準普爾 500 指數（不含息價格指數），1999/01–2026/01 完整日收盤資料。'
    },
    'CN_SSE': {
        'name': '滬深（上證指數）',
        'shortName': '上證指數',
        'indexName': 'SSE Composite (000001.SS)',
        'currency': 'CNY',
        'currencySymbol': '¥',
        'flag': 'CN',
        'color': '#f59e0b',
        'note': '上海證券綜合指數，涵蓋 1999/01–2026/01 完整 27 年日收盤資料（可與台/美/日同區間對比）。'
    },
    'CN_CSI300': {
        'name': '滬深 300 指數',
        'shortName': '滬深300',
        'indexName': 'CSI 300 (000300.SS)',
        'currency': 'CNY',
        'currencySymbol': '¥',
        'flag': 'CN',
        'color': '#d97706',
        'note': '滬深 300 指數自 2005/04/08 正式發布起算至 2026/01/30（21 年日收盤資料）。'
    },
    'JP': {
        'name': '日本日經 225',
        'shortName': '日股',
        'indexName': 'Nikkei 225 (^N225)',
        'currency': 'JPY',
        'currencySymbol': '¥',
        'flag': 'JP',
        'color': '#10b981',
        'note': '東京證券交易所日經平均股價指數（不含息價格指數），1999/01–2026/01 完整日收盤資料。'
    }
}

def parse_date(s):
    return datetime.date.fromisoformat(s)

def xirr(cashflows):
    """cashflows: list of (date_obj, amount). Negative = outflow, Positive = inflow."""
    t0 = cashflows[0][0]
    days = [(d - t0).days / 365.25 for d, _ in cashflows]
    amts = [a for _, a in cashflows]

    def npv(r):
        return sum(a / ((1.0 + r) ** t) for a, t in zip(amts, days))

    # Bisection in [-0.95, 5.0]
    lo, hi = -0.95, 5.0
    f_lo = npv(lo)
    f_hi = npv(hi)
    if f_lo * f_hi > 0:
        return None
    for _ in range(100):
        mid = (lo + hi) / 2.0
        f_mid = npv(mid)
        if abs(f_mid) < 1e-7 or (hi - lo) < 1e-9:
            return mid
        if f_lo * f_mid <= 0:
            hi, f_hi = mid, f_mid
        else:
            lo, f_lo = mid, f_mid
    return (lo + hi) / 2.0

processed = {}

for key, meta in META.items():
    rows = raw[key]
    by_yr = defaultdict(list)
    by_ym = {}
    for r in rows:
        yr = int(r['d'][:4])
        ym = r['d'][:7]
        by_yr[yr].append(r)
        by_ym[ym] = r  # last trading day of each month

    annual = []
    special_dates = {}
    for yr in sorted(by_yr.keys()):
        yr_rows = by_yr[yr]
        hi = max(yr_rows, key=lambda x: x['c'])
        lo = min(yr_rows, key=lambda x: x['c'])
        first = yr_rows[0]
        last = yr_rows[-1]
        annual.append({
            'y': yr,
            'hi': {'d': hi['d'], 'p': hi['c']},
            'lo': {'d': lo['d'], 'p': lo['c']},
            'first': {'d': first['d'], 'p': first['c']},
            'last': {'d': last['d'], 'p': last['c']},
        })
        special_dates[hi['d']] = hi['c']
        special_dates[lo['d']] = lo['c']

    # Build merged curve points: month-end closes + annual high/low exact dates
    curve_map = {}
    for ym, r in by_ym.items():
        curve_map[r['d']] = r['c']
    for d, p in special_dates.items():
        curve_map[d] = p
    # Ensure exact start and end dates
    curve_map[rows[0]['d']] = rows[0]['c']
    curve_map[rows[-1]['d']] = rows[-1]['c']

    series = [[d, curve_map[d]] for d in sorted(curve_map.keys())]

    # Verify backtest (1999..2025 or 2005..2025, 10,000/yr, valued at 2026-01-30)
    invest_years = [a for a in annual if a['y'] <= 2025]
    end_date = parse_date(rows[-1]['d'])
    end_price = rows[-1]['c']

    res_summary = {}
    for strat in ['hi', 'lo', 'first']:
        shares = 0.0
        cfs = []
        for a in invest_years:
            shares += 10000.0 / a[strat]['p']
            cfs.append((parse_date(a[strat]['d']), -10000.0))
        final_val = shares * end_price
        cost = len(invest_years) * 10000.0
        cfs.append((end_date, final_val))
        irr = xirr(cfs)
        res_summary[strat] = {
            'cost': cost,
            'final': round(final_val, 0),
            'profit': round(final_val - cost, 0),
            'total_ret_pct': round((final_val / cost - 1) * 100, 2),
            'xirr_pct': round(irr * 100, 2) if irr is not None else None,
        }

    print(f"\n=== {meta['name']} ({invest_years[0]['y']}–2025, {len(invest_years)} yrs, End {rows[-1]['d']} @ {end_price}) ===")
    for strat, label in [('hi', '每年高點'), ('lo', '每年低點'), ('first', '每年首日')]:
        s = res_summary[strat]
        print(f"  {label}: Cost={s['cost']:,.0f} | Final={s['final']:,.0f} | TotalRet={s['total_ret_pct']:+.2f}% | XIRR={s['xirr_pct']:+.2f}%")

    processed[key] = {
        'meta': meta,
        'startDate': rows[0]['d'],
        'endDate': rows[-1]['d'],
        'endPrice': end_price,
        'annual': annual,
        'series': series,
    }

with open('/home/antigravity/stock-backtest/data/market_data.json', 'w', encoding='utf-8') as f:
    json.dump(processed, f, ensure_ascii=False, separators=(',', ':'))

import os
print(f"\nSaved /home/antigravity/stock-backtest/data/market_data.json ({os.path.getsize('/home/antigravity/stock-backtest/data/market_data.json')/1024:.1f} KB)")
