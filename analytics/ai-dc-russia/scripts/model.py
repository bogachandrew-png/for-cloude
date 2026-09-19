# -*- coding: utf-8 -*-
"""Финансовая модель контейнерного ИИ-ЦОД в РФ. Базовая единица: модуль 1 МВт IT."""
import json, copy

USD = 84.20  # курс ЦБ РФ на 19.09.2026

A = dict(
    it_load_kw=1000, pue=1.20, idle_share=0.40,
    server_kw=12.0, gpu_per_server=8,
    server_price=40_000_000,      # параллельный импорт HGX 8×H200 (мир: $300–350k ≈ 25–29 млн ₽)
    dc_capex_per_kw=750_000, grid_connection=25_000_000, net_commissioning=60_000_000,
    elec_tariff=4.50, price0=300, price_decline=0.12,
    util_ramp=[0.45, 0.65, 0.72, 0.72, 0.70], horizon=5,
    tax_profit=0.25, tax_property=0.022, property_relief=0.50,
    gpu_life=4, dc_life=12, gpu_salvage=0.15,
    afr_gpu=0.02, om_infra=0.03, discount=0.22,
    headcount=26, salary=210_000,
)

def irr(fcf, lo=-0.95, hi=10.0, tol=1e-7):
    f = lambda r: sum(c/(1+r)**i for i, c in enumerate(fcf))
    if f(lo)*f(hi) > 0: return None
    for _ in range(300):
        mid = (lo+hi)/2
        if f(lo)*f(mid) <= 0: hi = mid
        else: lo = mid
        if hi-lo < tol: break
    return (lo+hi)/2

def build(**over):
    a = dict(A); a.update(over)
    n_srv = int(a['it_load_kw'] // a['server_kw']); n_gpu = n_srv*a['gpu_per_server']
    capex = dict(gpu=n_srv*a['server_price'], dc=a['it_load_kw']*a['dc_capex_per_kw'],
                 grid=a['grid_connection'], net=a['net_commissioning'])
    total = sum(capex.values())
    rows, fcf = [], [-total]
    for y in range(a['horizon']):
        util = a['util_ramp'][y]; price = a['price0']*(1-a['price_decline'])**y
        rev = n_gpu*price*8760*util
        draw = a['it_load_kw']*(a['idle_share']+(1-a['idle_share'])*util)*a['pue']
        elec = draw*8760*a['elec_tariff']
        mw = a['it_load_kw']/1000
        heads = 12 + 3*mw                              # ядро 12 чел + 3 чел на каждый МВт
        opex_items = dict(
            elec=elec,
            payroll=heads*a['salary']*12*1.30,
            connectivity=18_000_000 + 4_000_000*mw,    # магистраль: база + прирост
            maintenance=capex['dc']*a['om_infra']+capex['gpu']*a['afr_gpu'],
            site=8_000_000 + 12_000_000*mw,
            platform=12_000_000 + 2_000_000*mw,
            commissions=rev*0.10,
            marketing=25_000_000 + 5_000_000*mw,
            admin=15_000_000 + 3_000_000*mw,
            property_tax=capex['dc']*a['tax_property']*(1-a['property_relief']))
        opex = sum(opex_items.values()); ebitda = rev-opex
        dep = capex['gpu']/a['gpu_life']+(capex['dc']+capex['net'])/a['dc_life']
        tax = max(0.0, ebitda-dep)*a['tax_profit']
        cf = ebitda-tax
        if y == a['horizon']-1:
            cf += capex['gpu']*a['gpu_salvage']+capex['dc']*(1-a['horizon']/a['dc_life'])
        fcf.append(cf)
        rows.append(dict(year=y+1, util=util, price=round(price,1), revenue=rev,
                         opex=opex, opex_items=opex_items, ebitda=ebitda,
                         margin=ebitda/rev if rev else 0, dep=dep, tax=tax, cf=cf))
    npv = sum(c/(1+a['discount'])**i for i, c in enumerate(fcf))
    cum, pb = -total, None
    for i, c in enumerate(fcf[1:], 1):
        if pb is None and cum+c >= 0: pb = i-1+(-cum)/c
        cum += c
    return dict(assumptions=a, n_servers=n_srv, n_gpu=n_gpu, capex=capex, capex_total=total,
                years=rows, fcf=fcf, irr=irr(fcf), npv=npv, payback=pb,
                cum_cf=sum(fcf[1:]))

def fmt(m, name):
    print(f"\n{'='*80}\n{name}\n{'='*80}")
    print(f"Серверов {m['n_servers']} · GPU {m['n_gpu']} · CAPEX {m['capex_total']/1e6:,.0f} млн ₽"
          .replace(',',' ') + "   " + " · ".join(
          f"{k} {v/1e6:,.0f} ({v/m['capex_total']*100:.0f}%)".replace(',',' ') for k,v in m['capex'].items()))
    print(f"{'Год':<4}{'Util':>6}{'₽/GPU·ч':>9}{'Выручка':>10}{'OPEX':>9}{'EBITDA':>9}{'Маржа':>7}{'CF':>10}")
    for r in m['years']:
        print(f"{r['year']:<4}{r['util']*100:>5.0f}%{r['price']:>9.0f}{r['revenue']/1e6:>10,.0f}"
              f"{r['opex']/1e6:>9,.0f}{r['ebitda']/1e6:>9,.0f}{r['margin']*100:>6.0f}%{r['cf']/1e6:>10,.0f}"
              .replace(',',' '))
    i = m['irr']; pb = m['payback']
    print(f"IRR {i*100:.1f}%" if i is not None else "IRR: не определён")
    print(f"NPV@{m['assumptions']['discount']*100:.0f}% {m['npv']/1e6:,.0f} млн ₽".replace(',',' ')
          + f" · Окупаемость {pb:.1f} лет".replace('.',',') if pb else
          f"NPV@22% {m['npv']/1e6:,.0f} млн ₽ · Окупаемость > 5 лет".replace(',',' '))
    y2 = m['years'][1]
    print(f"Э/э: {y2['opex_items']['elec']/y2['opex']*100:.1f}% OPEX · "
          f"{y2['opex_items']['elec']/y2['revenue']*100:.1f}% выручки · "
          f"Сумма CF 5 лет {m['cum_cf']/1e6:,.0f} млн ₽".replace(',',' '))

S = {}
S['base'] = build()
S['pess'] = build(price0=220, util_ramp=[.35,.50,.55,.55,.50], price_decline=0.15, server_price=44_000_000)
S['opt']  = build(price0=380, util_ramp=[.60,.78,.85,.85,.80], price_decline=0.08, server_price=34_000_000)
S['host'] = build(dc_capex_per_kw=300_000, grid_connection=0, elec_tariff=5.40)
S['direct'] = build(server_price=27_000_000)   # закупка по мировой цене (льготный таможенный режим)
for k, n in [('base','БАЗОВЫЙ — H200 параллельный импорт, своя площадка'),
             ('pess','ПЕССИМИСТИЧНЫЙ — премия РФ схлопывается'),
             ('opt','ОПТИМИСТИЧНЫЙ — якорный take-or-pay + льготная закупка'),
             ('host','HOST — контейнер на площадке предприятия'),
             ('direct','ЖЕЛЕЗО ПО МИРОВОЙ ЦЕНЕ — 27 млн ₽/сервер')]:
    fmt(S[k], n)

# ───────── точки безубыточности
def solve(field, lo, hi, target_irr=0.22, **fixed):
    for _ in range(80):
        mid = (lo+hi)/2
        r = build(**{field: mid}, **fixed)['irr']
        r = -1 if r is None else r
        if (r < target_irr) == (field in ('server_price',)): hi = mid
        else: lo = mid
    return (lo+hi)/2

print(f"\n{'='*80}\nТОЧКИ БЕЗУБЫТОЧНОСТИ (порог IRR = 22%)\n{'='*80}")
p = solve('price0', 100, 900); print(f"Минимальная стартовая ставка при железе по 40 млн ₽: {p:,.0f} ₽/GPU·час".replace(',',' '))
sp = solve('server_price', 5_000_000, 60_000_000); print(f"Максимальная цена сервера при ставке 300 ₽/ч: {sp/1e6:,.1f} млн ₽".replace(',',' '))

print(f"\n{'='*80}\nЧУВСТВИТЕЛЬНОСТЬ К ТАРИФУ НА ЭЛЕКТРОЭНЕРГИЮ (базовый сценарий)\n{'='*80}")
print(f"{'₽/кВт·ч':>9}{'Затраты на э/э, млн ₽/год':>28}{'IRR':>9}{'Δ IRR к 3,0 ₽':>15}")
ref = build(elec_tariff=3.0)['irr']
tariff_rows = []
for t in [2.5, 3.0, 4.5, 6.0, 7.5, 9.0]:
    m = build(elec_tariff=t); e = m['years'][1]['opex_items']['elec']
    tariff_rows.append(dict(tariff=t, elec=e, irr=m['irr']))
    print(f"{t:>9.1f}{e/1e6:>28,.0f}{m['irr']*100:>8.1f}%{(m['irr']-ref)*100:>14.1f} п.п.".replace(',',' '))

print(f"\n{'='*80}\nЧУВСТВИТЕЛЬНОСТЬ IRR: СТАВКА × УТИЛИЗАЦИЯ (железо 40 млн ₽/сервер)\n{'='*80}")
prices = [200, 250, 300, 350, 400, 450]
utils  = [0.45, 0.55, 0.65, 0.75, 0.85]
grid = []
hdr = '₽/ч | util'
print(f"{hdr:<11}" + "".join(f"{u*100:>9.0f}%" for u in utils))
for pr in prices:
    row = []
    for u in utils:
        ramp = [round(min(u, u*0.7+0.05),3), u, min(u*1.08,0.92), min(u*1.08,0.92), u]
        r = build(price0=pr, util_ramp=ramp)['irr']
        row.append(None if r is None else r)
    grid.append(dict(price=pr, irrs=row))
    print(f"{pr:<11}" + "".join(f"{(v*100):>9.1f}" if v is not None else f"{'—':>10}" for v in row))


print(f"\n{'='*80}\nЭФФЕКТ МАСШТАБА (базовые допущения, ставка 350 ₽/GPU·ч)\n{'='*80}")
print(f"{'МВт':>5}{'CAPEX, млрд ₽':>16}{'OPEX Y2, млн ₽':>17}{'OPEX/МВт':>11}{'EBITDA-маржа Y2':>18}{'IRR':>9}")
scale_rows = []
for mw in [0.5, 1, 2, 5, 10, 30]:
    m = build(it_load_kw=int(mw*1000), price0=350)
    y2 = m['years'][1]
    scale_rows.append(dict(mw=mw, capex=m['capex_total'], opex=y2['opex'],
                           opex_per_mw=y2['opex']/mw, margin=y2['margin'], irr=m['irr']))
    print(f"{mw:>5}{m['capex_total']/1e9:>16.2f}{y2['opex']/1e6:>17,.0f}{y2['opex']/mw/1e6:>11,.0f}"
          f"{y2['margin']*100:>17.1f}%{m['irr']*100:>8.1f}%".replace(',',' '))

print(f"\n{'='*80}\nПРИ КАКОЙ СТАВКЕ ПРОЕКТ ВЫХОДИТ В ПЛЮС (10 МВт, утилизация 75%)\n{'='*80}")
print(f"{'₽/GPU·ч':>9}{'$/GPU·ч':>10}{'IRR':>9}{'NPV@22%, млн ₽':>18}{'Окупаемость':>14}")
price_rows = []
for pr in [300, 400, 500, 600, 700, 800]:
    m = build(it_load_kw=10000, price0=pr, util_ramp=[.55,.75,.80,.80,.78])
    pb = f"{m['payback']:.1f} лет" if m['payback'] else "> 5 лет"
    price_rows.append(dict(price=pr, irr=m['irr'], npv=m['npv'], payback=m['payback']))
    print(f"{pr:>9}{pr/84.2:>10.2f}{m['irr']*100:>8.1f}%{m['npv']/1e6:>18,.0f}{pb:>14}".replace(',',' '))

print(f"\n{'='*80}\nЧТО ПОКУПАЕТ ИНВЕСТОР ЗА 30 МЛН ₽ (без НДС)\n{'='*80}")
ticket_rows = []
for label, price, kw, rate in [
    ("8×H200 SXM — обучение больших моделей", 40_000_000, 12.0, 300),
    ("8×H100 SXM — обучение и инференс",      26_000_000, 10.5, 235),
    ("8×L40S — инференс, дообучение",         13_000_000,  4.8,  85),
    ("8×RTX 6000 Ada — инференс, графика",     7_500_000,  3.6,  62)]:
    sh = 30_000_000/price; rev = 8*rate*8760*0.65*sh
    ticket_rows.append(dict(label=label, price=price, share=sh, gpus=8*sh,
                            kw=kw*sh, revenue=rev, gross_yield=rev/30_000_000))
    print(f"{label:<40}{sh:>5.2f} сервера {8*sh:>5.1f} GPU {kw*sh:>5.1f} кВт  "
          f"валовая выручка {rev/1e6:>5.1f} млн ₽/год ({rev/30e6*100:>4.1f}% от вложений)")

import json
json.dump(dict(scenarios=S, tariff=tariff_rows, sens=dict(prices=prices, utils=utils, grid=grid),
               breakeven=dict(price=p, server_price=sp), scale=scale_rows,
               price_curve=price_rows, tickets=ticket_rows),
          open('model.json','w'), ensure_ascii=False, default=float)
print("\n→ model.json сохранён")
