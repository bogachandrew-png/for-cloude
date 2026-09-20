# -*- coding: utf-8 -*-
"""Финальное сравнение: вклад / майнинг / аренда GPU. Честные числа, без сглаживания."""
USD = 84.20
def irr(fcf, lo=-0.95, hi=10.0, tol=1e-7):
    f=lambda r: sum(c/(1+r)**i for i,c in enumerate(fcf))
    if f(lo)*f(hi)>0: return None
    for _ in range(300):
        mid=(lo+hi)/2
        if f(lo)*f(mid)<=0: hi=mid
        else: lo=mid
        if hi-lo<tol: break
    return (lo+hi)/2

TICKET=30_000_000

# ── 1. Вклад: капитализация, снижающаяся ставка вслед за ключевой, НДФЛ сверх порога
DEP_PATH=[0.130,0.120,0.110,0.105,0.100]; KEY_PATH=[0.14,0.13,0.12,0.11,0.10]
def run_deposit(ticket=TICKET):
    bal=ticket; rows=[]
    for r,k in zip(DEP_PATH,KEY_PATH):
        gross=bal*r; exempt=1_000_000*k; tax=max(0,gross-exempt)*0.13; net=gross-tax
        rows.append((r,gross,tax,net)); bal+=net
    return rows, bal
dep_rows, dep_final = run_deposit()
dep_cagr=(dep_final/TICKET)**(1/5)-1
print("ВКЛАД, 30 млн ₽, капитализация чистых процентов:")
for i,(r,g,t,n) in enumerate(dep_rows,1):
    print(f"  Год {i}: ставка {r*100:.1f}%  начислено {g/1e6:.2f}  налог {t/1e6:.2f}  чистыми {n/1e6:.2f} млн ₽")
print(f"  ИТОГО через 5 лет: {dep_final/1e6:.1f} млн ₽  (CAGR {dep_cagr*100:.1f}%/год, ×{dep_final/TICKET:.2f})\n")

# ── 2. Майнинг: год-1 экономика снизу вверх (без спекулятивного прогноза на 5 лет)
ASIC_TH=200; ASIC_KW=3.5; ASIC_PRICE=180_000; HASHPRICE0=52/1000; TARIFF=4.5
day_rev_usd = ASIC_TH*HASHPRICE0
day_rev = day_rev_usd*USD
day_elec = ASIC_KW*24*TARIFF
day_margin = day_rev-day_elec
year_margin = day_margin*365
print("МАЙНИНГ — экономика одного ASIC (Antminer S21, 200 TH/с, 3,5 кВт) сегодня:")
print(f"  Выручка/сутки: ${day_rev_usd:.2f} = {day_rev:.0f} ₽   Электричество/сутки: {day_elec:.0f} ₽ (тариф {TARIFF} ₽/кВт·ч)")
print(f"  Валовая маржа/сутки: {day_margin:.0f} ₽  →  за год: {year_margin/1e6:.2f} млн ₽")
print(f"  Цена ASIC: {ASIC_PRICE/1e3:.0f} тыс ₽  →  простая окупаемость по марже: {ASIC_PRICE/year_margin*12:.1f} мес (БЕЗ учёта роста сложности сети и охраны/обслуживания)")
print(f"  Ориентир CoinShares (сент. 2026): ИИ-инфраструктура ~$1,5 млн/МВт/год против биткоин-майнинга ~$0,5 млн/МВт/год")
print(f"  Три структурных риска, которых нет у аренды GPU: рост сложности сети (хешрейт +100% за 12 мес),")
print(f"  волатильность курса BTC, и халвинг ~март/апрель 2028 — награда за блок упадёт с 3,125 до 1,5625 BTC,")
print(f"  то есть выручка сети мгновенно упадёт вдвое при прочих равных.\n")

# ── 3. Аренда GPU — из основной модели
exec(open('model.py',encoding='utf-8').read().split("base = build()")[0])
def scale_to_ticket(m, ticket=TICKET):
    share=ticket/m['capex_total']
    return [c*share for c in m['fcf']]

SCN=[
 ("Пессимистичный, 1 МВт", dict(it_load_kw=1000, price0=220, util_ramp=[.35,.50,.55,.55,.50])),
 ("Базовый, 1 МВт",        dict(it_load_kw=1000, price0=300, util_ramp=[.45,.65,.72,.72,.70])),
 ("Базовый, 10 МВт",       dict(it_load_kw=10000, price0=350, util_ramp=[.55,.75,.80,.80,.78])),
 ("Оптимистичный, 10 МВт", dict(it_load_kw=10000, price0=500, util_ramp=[.65,.85,.90,.90,.88])),
]
print(f"{'='*86}\nИТОГ: ЧТО ДАЮТ 30 МЛН ₽ ЗА 5 ЛЕТ — ЧЕСТНОЕ СРАВНЕНИЕ\n{'='*86}")
print(f"{'Инструмент':<32}{'Итог, млн ₽':>13}{'× к вложенному':>16}{'CAGR/год':>11}{'IRR':>9}")
print(f"{'Банковский вклад':<32}{dep_final/1e6:>13.1f}{dep_final/TICKET:>16.2f}{dep_cagr*100:>10.1f}%{'—':>9}")
results=[]
for name,kw in SCN:
    m=build(**kw)
    fcf_t = scale_to_ticket(m)
    end = sum(fcf_t[1:])
    cagr=(end/TICKET)**(1/5)-1
    i=irr(fcf_t)
    results.append((name,end,cagr,i))
    print(f"{name:<32}{end/1e6:>13.1f}{end/TICKET:>16.2f}{cagr*100:>10.1f}%{(str(round(i*100,1))+'%') if i is not None else '—':>9}")

print(f"\n{'='*86}\nПРИ КАКИХ УСЛОВИЯХ ПРОЕКТ ОБГОНЯЕТ ВКЛАД (нужен CAGR > {dep_cagr*100:.1f}%/год)\n{'='*86}")
for mw in [1,5,10,20]:
    for price in [350,400,450,500]:
        m=build(it_load_kw=mw*1000, price0=price, util_ramp=[.55,.75,.80,.80,.78])
        end=sum(scale_to_ticket(m)[1:]); cagr=(end/TICKET)**(1/5)-1
        flag = "✓ обгоняет вклад" if cagr>dep_cagr else ""
        if flag: print(f"  {mw:>3} МВт, {price} ₽/GPU·час, утилизация 75-80%: CAGR {cagr*100:.1f}%/год {flag}"); break
