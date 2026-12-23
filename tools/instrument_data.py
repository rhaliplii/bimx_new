# -*- coding: utf-8 -*-
"""Datele de piață ale unui instrument, din vederile ARENA (v_*.json), într-un singur fișier JSON pentru pagina instrumentului.

    python3 tools/instrument_data.py MAIB VCTB=VICB [--demo]
    python3 tools/instrument_data.py --rapoarte [MAIB VCTB]    (date REALE: exporturile ARENA din rapoartele zilnice;
                                                               fără simboluri: toate din tools/emitenti/; rulat automat de raport_zilnic.py)

--demo (doar pentru prototip): completează istoricul cu valori generate, ca să se vadă perioadele graficului.

Citește docs/tickerdata/ și scrie dist/date/instrumente/<SIMBOL>.json. Cu --rapoarte scrie în
src/bimx-mirror/shared/date/instrumente/<SIMBOL>.json (în git), de unde build-ul îl copiază în dist/date/instrumente/:
exporturile Excel (docs/, în afara git) nu ajung pe GitHub, datele extrase din ele da. Se folosește doar piața principală a
instrumentului (main_market din v_active_instruments). Prețurile rămân exact cum vin din ARENA (ca text zecimal).
Prototip: aceeași formă a fișierului o va produce mai târziu exportul periodic sau API-ul read-only.
"""
import json
import random
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
TRADES_SHOWN = 30


def num(v):
    """„480.000000” → „480”, „1.350000” → „1.35”: fără zerourile de la coadă, fără rotunjire."""
    if v is None:
        return None
    s = str(v)
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


def load(folder, name):
    return json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))


def build(symbol, folder):
    inst = next((i for i in load(folder, "v_active_instruments") if i["symbol"] == symbol), None)
    if not inst:
        raise SystemExit(f"{symbol} nu e în v_active_instruments")
    market = inst["main_market"]
    mine = lambda rows: [r for r in rows if r["symbol"] == symbol and r["market"] == market]   # noqa: E731

    trades = sorted(mine(load(folder, "v_latest_trades")), key=lambda t: t["trade_time"])
    daily = sorted(mine(load(folder, "v_ohlcv_1d")), key=lambda r: r["bucket_time"])
    five = sorted(mine(load(folder, "v_ohlcv_5m")), key=lambda r: r["bucket_time"])
    quote = next(iter(mine(load(folder, "v_latest_quotes"))), None)

    bars = [[r["bucket_time"][:10], num(r["open"]), num(r["high"]), num(r["low"]), num(r["close"]),
             num(r["volume"]), num(r["value"]), r["trades_count"]] for r in daily]
    last_day = bars[-1][0] if bars else None
    intraday = [[r["bucket_time"][11:16], num(r["open"]), num(r["high"]), num(r["low"]), num(r["close"]), num(r["volume"])]
                for r in five if last_day and r["bucket_time"].startswith(last_day)]
    out = {
        "symbol": symbol,
        "isin": inst["isin"],
        "type": inst["symbol_type"],
        "market": market,
        "currency": inst["trading_currency"],
        "tick_table": inst["tick_size_table"],
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "source": str(folder.relative_to(ROOT)) if folder.is_relative_to(ROOT) else folder.name,
        "test": "tickerdata" in str(folder),
        "last": None,
        "quote": None,
        "daily": bars,                    # [data, deschidere, maxim, minim, închidere, volum, valoare, tranzacții]
        "intraday": {"day": last_day, "bars": intraday},   # bare de 5 minute ale ultimei zile cu tranzacții
        "trades": [[t["trade_time"][:19], num(t["trade_price"]), num(t["trade_volume"]), num(t["trade_value"])]
                   for t in reversed(trades[-TRADES_SHOWN:])],
    }
    if trades:
        out["last"] = {"price": num(trades[-1]["trade_price"]), "time": trades[-1]["trade_time"][:19],
                       "prev_close": bars[-2][4] if len(bars) > 1 else None}
    if quote:
        out["quote"] = {"bid": num(quote["best_bid_price"]), "bid_qty": num(quote["best_bid_volume"]),
                        "ask": num(quote["best_ask_price"]), "ask_qty": num(quote["best_ask_volume"]),
                        "reference": num(quote["reference_price"]), "time": quote["quote_time"][:19],
                        "status": quote["symbol_market_status"]}
    return out


def demo_fill(data, years=2):
    """DOAR PENTRU PROTOTIP: completează istoricul zilnic (zilele lucrătoare lipsă, ~2 ani înapoi)
    cu valori generate (mers aleator legat de prețurile reale). Zilele reale rămân neatinse;
    cele generate au volumul 0 și sunt marcate în data["demo"]."""
    real = {b[0]: b for b in data["daily"]}
    if not real:
        return
    rnd = random.Random(data["symbol"])
    tick = lambda x: round(max(x, 1) * 2) / 2            # noqa: E731 — pas de 0,5
    days = sorted(real)
    end, first = date.fromisoformat(days[-1]), date.fromisoformat(days[0])
    start = end - timedelta(days=365 * years)
    # înainte de prima zi reală: mers aleator înapoi, pornind de la prima deschidere reală
    back, px, d = [], float(real[days[0]][1]), first - timedelta(days=1)
    while d >= start:
        if d.weekday() < 5:
            px = px / (1 + rnd.gauss(0.0006, 0.014))
            back.append(d.isoformat())
            real.setdefault(d.isoformat(), None)
            data.setdefault("_px", {})[d.isoformat()] = px
        d -= timedelta(days=1)
    # între zilele reale: punte liniară între închideri, cu zgomot mic
    for a, b in zip(days, days[1:]):
        da, db = date.fromisoformat(a), date.fromisoformat(b)
        ca, cb, n = float(real[a][4]), float(real[b][1]), (db - da).days
        for k in range(1, n):
            d = da + timedelta(days=k)
            if d.weekday() < 5:
                data["_px"][d.isoformat()] = ca + (cb - ca) * k / n + rnd.gauss(0, abs(cb) * 0.006)
    bars = []
    for day in sorted(set(real) | set(data["_px"])):
        if real.get(day):
            bars.append(real[day])
            continue
        c = data["_px"].get(day)
        if c is None:
            continue
        o = c * (1 + rnd.gauss(0, 0.005))
        h, l = max(o, c) * (1 + abs(rnd.gauss(0, 0.004))), min(o, c) * (1 - abs(rnd.gauss(0, 0.004)))
        bars.append([day, num(tick(o)), num(tick(h)), num(tick(l)), num(tick(c)), "0", "0", 0])
    data.pop("_px", None)
    data["daily"] = bars
    data["demo"] = {"before": days[0], "note": "istoric generat pentru demonstrație"}


def from_reports(symbol):
    """Date REALE din exporturile ședințelor (docs/transactions/*.xlsx, aceleași ca pentru rapoartele zilnice).
    Zilele de ședință = rapoartele zilnice publicate (Raport_zilnic_ZZ.LL.AAAA.pdf), cu sau fără tranzacții.
    Exportul dă doar totalurile pe zi: nu avem tranzacțiile una câte una și nici barele intraday."""
    from decimal import Decimal
    import raport_zilnic as R
    day = lambda v: R.moment(v).date().isoformat()                                   # noqa: E731
    pdfs = (ROOT / "src/bimx-mirror/shared/wp-content/uploads/rapoarte-zilnice").glob("Raport_zilnic_*.pdf")
    days = sorted(datetime.strptime(p.stem[-10:], "%d.%m.%Y").date().isoformat() for p in pdfs)
    summary, orders = {}, None
    for f in sorted((ROOT / "docs/transactions").glob("*.xlsx")):
        kind, rows = R.read(f)
        if kind == "summary":
            for r in rows:
                if r["Symbol"] == symbol and r.get("Primary", "Yes") == "Yes":
                    summary[day(r["Date"])] = r
        else:   # ordinele active: păstrăm exportul cel mai recent (data din numele fișierului)
            d = re.search(r"(\d{2})\.?(\d{2})\.?(\d{4})", f.name)
            when = f"{d.group(3)}-{d.group(2)}-{d.group(1)}"
            if not orders or when > orders[0]:
                orders = (when, [r for r in rows if r["Symbol"] == symbol])
    days = sorted(set(days) | set(summary))
    bars, sessions = [], []
    for d in days:
        r = summary.get(d)
        if r and int(r["Trade Count"] or 0):
            bars.append([d, num(r["Open"]), num(r["High"]), num(r["Low"]), num(r["Close"]),
                         num(r["Volume"]), num(r["Total Value(traded)"]), int(r["Trade Count"])])
        sessions.append([d] + ([num(r[k]) for k in ("Open", "High", "Low", "Close", "Average", "Volume", "Total Value(traded)")]
                               + [int(r["Trade Count"]), num(r["Crt.Ref.Price"]), num(r["Close Change(%)"])]
                               if r and int(r["Trade Count"] or 0) else [None] * 7 + [0, None, None]))
    out = {"symbol": symbol, "currency": "MDL", "market": "RSREG", "test": False,
           "source": "exporturile ARENA ale ședințelor (rapoartele zilnice BIMx)",
           "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
           "last": None, "quote": None, "daily": bars, "sessions": list(reversed(sessions)),
           "intraday": {"day": None, "bars": []}, "trades": []}
    if bars:
        r = summary[bars[-1][0]]
        prev = Decimal(r["Close"]) - Decimal(r["Close Change"] or "0")
        out["last"] = {"price": num(r["Close"]), "time": bars[-1][0], "prev_close": num(prev)}
    ref = next((x[9] for x in out["sessions"] if x[9]), None)
    if orders:
        side = lambda s: [(Decimal(o["Price"]), Decimal(o["Volume"])) for o in orders[1] if o["Side"] == s]   # noqa: E731
        buy, sell = side("Buy"), side("Sell")
        bid = max((p for p, _ in buy), default=None)
        ask = min((p for p, _ in sell), default=None)
        out["quote"] = {"bid": num(bid), "bid_qty": num(sum(q for p, q in buy if p == bid)) if bid else None,
                        "ask": num(ask), "ask_qty": num(sum(q for p, q in sell if p == ask)) if ask else None,
                        "reference": ref, "time": orders[0]}
    elif ref:
        out["quote"] = {"bid": None, "bid_qty": None, "ask": None, "ask_qty": None, "reference": ref, "time": None}
    return out


def quotes():
    """Pagina „Cotații”: ultima ședință cu tranzacții a fiecărui instrument tranzacționat (orice simbol din exporturi, nu doar cele cu pagină)."""
    import raport_zilnic as R
    last = {}
    for f in (ROOT / "docs/transactions").glob("*.xlsx"):
        kind, rows = R.read(f)
        for r in rows if kind == "summary" else []:
            if r.get("Primary", "Yes") == "Yes" and int(r["Trade Count"] or 0):
                d = R.moment(r["Date"]).date().isoformat()
                if d > last.get(r["Symbol"], {"date": ""})["date"]:
                    last[r["Symbol"]] = {"symbol": r["Symbol"], "price": num(r["Close"]), "change_pct": num(r["Close Change(%)"]),
                                         "volume": num(r["Volume"]), "date": d}
    pdfs = (ROOT / "src/bimx-mirror/shared/wp-content/uploads/rapoarte-zilnice").glob("Raport_zilnic_*.pdf")
    session = max(datetime.strptime(p.stem[-10:], "%d.%m.%Y").date().isoformat() for p in pdfs)
    return {"session": session, "rows": [last[s] for s in sorted(last, key=lambda s: (s not in SYMBOLS, s))]}   # întâi cele cu pagină


SYMBOLS = sorted(p.stem for p in (ROOT / "tools/emitenti").glob("*.json"))   # instrumentele cu pagină
DATA_SRC = ROOT / "src/bimx-mirror/shared/date/instrumente"


def refresh(symbols=None):
    """Datele reale ale instrumentelor, din rapoartele zilnice, în src/ (build-ul le copiază în dist/)."""
    for symbol in symbols or SYMBOLS:
        data = from_reports(symbol)
        target = DATA_SRC / f"{symbol}.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(f"ok {target.relative_to(ROOT)} (real): {len(data['sessions'])} ședințe, {len(data['daily'])} cu tranzacții, "
              f"ultimul preț {data['last'] and data['last']['price']}, ofertă {data['quote'] and data['quote']['ask']}")
    q = quotes()
    target = DATA_SRC.parent / "cotatii.json"
    target.write_text(json.dumps(q, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"ok {target.relative_to(ROOT)}: {len(q['rows'])} instrumente tranzacționate, ședința {q['session']}")


def main():
    # argumente: SIMBOL sau SIMBOL=SIMBOL_ÎN_SURSĂ (ex. VCTB=VICB: datele de test ARENA au alt simbol decât BIMx)
    folder = ROOT / "docs/tickerdata"
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--rapoarte" in sys.argv:
        refresh(args)
        return
    for arg in args or ["MAIB"]:
        symbol, _, src = arg.partition("=")
        data = build(src or symbol, folder.resolve())
        data["symbol"] = symbol
        if "--demo" in sys.argv:
            demo_fill(data)
        target = ROOT / f"dist/date/instrumente/{symbol}.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(f"ok {target.relative_to(ROOT)}: {len(data['daily'])} zile, {len(data['trades'])} tranzacții, ultima {data['last'] and data['last']['time']}")


if __name__ == "__main__":
    main()
