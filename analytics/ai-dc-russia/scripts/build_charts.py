# -*- coding: utf-8 -*-
"""Генератор SVG-графиков для отчёта. Геометрия считается, не рисуется на глаз."""
import json
E = lambda s: str(s).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def n(v, d=1):
    s = f"{v:,.{d}f}".replace(',', ' ').replace('.', ',')
    return s

# ═══════════════ A. Ландшафт цен аренды H100/H200 — горизонтальные диапазоны
def chart_prices():
    rows = [
        ("Гиперскейлеры, 2026",                      7.89, 12.29, None, False),
        ("Мир, начало 2024",                         8.00, 10.00, None, False),
        ("Россия, H200, сентябрь 2026",              5.02,  6.64, None, True),
        ("Спец. GPU-облака, медиана, 2026",          None, None,  4.17, False),
        ("Россия, H100, сентябрь 2026",              None, None,  4.12, True),
        ("Мир, II квартал 2026",                     1.80,  3.50, None, False),
        ("Маркетплейсы, минимум, 2026",              1.38,  1.49, None, False),
    ]
    W, LW, RW = 846, 292, 122
    top, rh, gap = 34, 25, 9
    PW = W - LW - RW
    H = top + len(rows)*(rh+gap) + 30
    xmax = 13.0
    X = lambda v: LW + v/xmax*PW
    p = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Диапазоны ставок аренды GPU, долларов за GPU-час">']
    for t in [0,2,4,6,8,10,12]:
        p.append(f'<line x1="{X(t):.1f}" y1="{top-8}" x2="{X(t):.1f}" y2="{H-26}" stroke="var(--hair)" stroke-width="1"/>')
        p.append(f'<text class="axis" x="{X(t):.1f}" y="{H-10}" text-anchor="middle">${t}</text>')
    for i,(lab, lo, hi, pt, is_ru) in enumerate(rows):
        y = top + i*(rh+gap)
        col = "var(--s2)" if is_ru else "var(--s1)"
        p.append(f'<text class="catlabel" x="{LW-12}" y="{y+rh/2+4.5}" text-anchor="end">{E(lab)}</text>')
        if pt is None:
            x1, x2 = X(lo), X(hi)
            p.append(f'<g class="mark"><title>{E(lab)}: ${n(lo,2)}–{n(hi,2)} за GPU-час</title>')
            p.append(f'<rect x="{x1:.1f}" y="{y+rh/2-5}" width="{max(x2-x1,3):.1f}" height="10" rx="4" fill="{col}"/>')
            p.append(f'<rect x="{x1:.1f}" y="{y}" width="{max(x2-x1,3)+70:.1f}" height="{rh}" fill="transparent"/></g>')
            p.append(f'<text class="dlabel" x="{x2+9:.1f}" y="{y+rh/2+4.5}">${n(lo,2)}–{n(hi,2)}</text>')
        else:
            cx = X(pt)
            p.append(f'<g class="mark"><title>{E(lab)}: ${n(pt,2)} за GPU-час</title>')
            p.append(f'<circle cx="{cx:.1f}" cy="{y+rh/2}" r="5.5" fill="{col}" stroke="var(--surface)" stroke-width="2"/>')
            p.append(f'<rect x="{cx-14:.1f}" y="{y}" width="84" height="{rh}" fill="transparent"/></g>')
            p.append(f'<text class="dlabel" x="{cx+13:.1f}" y="{y+rh/2+4.5}">${n(pt,2)}</text>')
    p.append(f'<line x1="{LW}" y1="{top-8}" x2="{LW}" y2="{H-26}" stroke="var(--hair-2)" stroke-width="1"/>')
    p.append('</svg>')
    return "\n".join(p)

# ═══════════════ B. Премия российского рынка — сгруппированные столбцы
def chart_premium():
    cats = [("NVIDIA H100", 1.75, 1.65), ("NVIDIA H200", 1.90, 1.76)]
    W, H = 700, 300
    L, R, T, B = 52, 20, 26, 54
    PW, PH = W-L-R, H-T-B
    ymax = 2.0
    Y = lambda v: T + (1 - v/ymax)*PH
    p = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Отношение российских цен к мировым, разы">']
    for t in [0,0.5,1.0,1.5,2.0]:
        y = Y(t)
        p.append(f'<line x1="{L}" y1="{y:.1f}" x2="{W-R}" y2="{y:.1f}" stroke="var(--hair)" stroke-width="1"/>')
        p.append(f'<text class="axis" x="{L-10}" y="{y+4:.1f}" text-anchor="end">×{n(t,1)}</text>')
    y1 = Y(1.0)
    p.append(f'<line x1="{L}" y1="{y1:.1f}" x2="{W-R}" y2="{y1:.1f}" stroke="var(--hair-2)" stroke-width="1.5"/>')
    p.append(f'<text class="axis" x="{W-R-4}" y="{y1-8:.1f}" text-anchor="end" style="fill:var(--ink-2)">паритет с мировой ценой</text>')
    bw, bg, grp = 46, 14, PW/len(cats)
    for i,(cat, hw, rent) in enumerate(cats):
        cx = L + grp*(i+0.5)
        for j,(v, col, nm) in enumerate([(hw,"var(--s1)","железо"), (rent,"var(--s2)","аренда")]):
            x = cx - (bw+bg)/2 + j*(bw+bg) - bw/2
            top_y = Y(v)
            p.append(f'<g class="mark"><title>{E(cat)}, {nm}: в {n(v,2)} раза дороже мировой цены</title>')
            p.append(f'<rect x="{x:.1f}" y="{top_y:.1f}" width="{bw}" height="{y1-top_y:.1f}" rx="4" fill="{col}"/>')
            p.append(f'<rect x="{x:.1f}" y="{y1-5:.1f}" width="{bw}" height="5" fill="{col}"/>')
            p.append(f'<rect x="{x-6:.1f}" y="{T}" width="{bw+12}" height="{PH}" fill="transparent"/></g>')
            p.append(f'<text class="dlabel" x="{x+bw/2:.1f}" y="{top_y-8:.1f}" text-anchor="middle">×{n(v,2)}</text>')
        p.append(f'<text class="catlabel" x="{cx:.1f}" y="{H-B+22}" text-anchor="middle" style="font-weight:500">{E(cat)}</text>')
    p.append(f'<line x1="{L}" y1="{Y(0):.1f}" x2="{W-R}" y2="{Y(0):.1f}" stroke="var(--hair-2)" stroke-width="1"/>')
    p.append('</svg>')
    return "\n".join(p)

# ═══════════════ C. Торнадо: рычаги IRR
def chart_tornado():
    rows = [
        ("Ставка аренды",            "250 ₽/ч", "450 ₽/ч",   -10.3, 8.0),
        ("Цена сервера",             "48 млн ₽", "27 млн ₽",   -4.6, 9.2),
        ("Эрозия ставки",            "12%/год", "0%/год",       0.0, 7.1),
        ("Утилизация",               "75%", "85%",              0.0, 4.1),
        ("Отказы GPU",              "5% CAPEX", "2% CAPEX",   -3.2, 0.0),
        ("CAPEX площадки",           "свой ЦОД", "−60%, host", 0.0, 3.1),
        ("Тариф электроэнергии",     "7,5 ₽/кВт·ч", "2,5 ₽/кВт·ч", -0.8, 0.5),
    ]
    W = 748; LW = 196; RW = 108; top = 30; rh = 27; gap = 11
    PW = W - LW - RW
    H = top + len(rows)*(rh+gap) + 34
    lim = 11.0
    X = lambda v: LW + (v+lim)/(2*lim)*PW
    p = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Влияние факторов на IRR проекта, процентных пунктов">']
    for t in [-10,-5,0,5,10]:
        x = X(t)
        p.append(f'<line x1="{x:.1f}" y1="{top-8}" x2="{x:.1f}" y2="{H-28}" stroke="var(--hair)" stroke-width="1"/>')
        p.append(f'<text class="axis" x="{x:.1f}" y="{H-10}" text-anchor="middle">{"+" if t>0 else ""}{t}</text>')
    x0 = X(0)
    for i,(lab, lo_t, hi_t, lo, hi) in enumerate(rows):
        y = top + i*(rh+gap); yc = y + rh/2
        p.append(f'<text class="catlabel" x="{LW-12}" y="{yc+4.5}" text-anchor="end" style="font-weight:500">{E(lab)}</text>')
        if lo < 0:
            x1 = X(lo)
            p.append(f'<g class="mark"><title>{E(lab)} — {E(lo_t)}: {n(lo,1)} п.п. к IRR</title>'
                     f'<rect x="{x1:.1f}" y="{y+4}" width="{x0-x1-1:.1f}" height="{rh-8}" rx="3" fill="var(--r4)"/>'
                     f'<rect x="{x1:.1f}" y="{y}" width="{x0-x1:.1f}" height="{rh}" fill="transparent"/></g>')
            p.append(f'<text class="dlabel" x="{x1-8:.1f}" y="{yc+4.5}" text-anchor="end">{n(lo,1)}</text>')
        if hi > 0:
            x2 = X(hi)
            p.append(f'<g class="mark"><title>{E(lab)} — {E(hi_t)}: +{n(hi,1)} п.п. к IRR</title>'
                     f'<rect x="{x0+1:.1f}" y="{y+4}" width="{x2-x0-1:.1f}" height="{rh-8}" rx="3" fill="var(--b4)"/>'
                     f'<rect x="{x0:.1f}" y="{y}" width="{x2-x0:.1f}" height="{rh}" fill="transparent"/></g>')
            p.append(f'<text class="dlabel" x="{x2+8:.1f}" y="{yc+4.5}">+{n(hi,1)}</text>')
        p.append(f'<text class="axis" x="{W-RW+64}" y="{yc+4.5}" text-anchor="end" style="font-size:10.5px">{E(lo_t)} → {E(hi_t)}</text>')
    p.append(f'<line x1="{x0:.1f}" y1="{top-8}" x2="{x0:.1f}" y2="{H-28}" stroke="var(--hair-2)" stroke-width="1.5"/>')
    p.append('</svg>')
    return "\n".join(p)

# ═══════════════ D. Эффект масштаба
def chart_scale():
    data = [(0.5,519),(1,404),(2,345),(5,311),(10,299),(30,291)]
    W,H = 690, 286
    L,R,T,B = 56, 22, 30, 56
    PW,PH = W-L-R, H-T-B
    ymax = 560
    Y = lambda v: T + (1-v/ymax)*PH
    p=[f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Операционные расходы на мегаватт в зависимости от масштаба">']
    for t in [0,100,200,300,400,500]:
        y=Y(t)
        p.append(f'<line x1="{L}" y1="{y:.1f}" x2="{W-R}" y2="{y:.1f}" stroke="var(--hair)" stroke-width="1"/>')
        p.append(f'<text class="axis" x="{L-10}" y="{y+4:.1f}" text-anchor="end">{t}</text>')
    bw = 52; slot = PW/len(data)
    for i,(mw,v) in enumerate(data):
        cx = L + slot*(i+0.5); x = cx-bw/2; ty = Y(v)
        lbl = f"{mw:g}".replace('.',',')
        p.append(f'<g class="mark"><title>{lbl} МВт: {v} млн ₽ операционных расходов на мегаватт в год</title>'
                 f'<rect x="{x:.1f}" y="{ty:.1f}" width="{bw}" height="{Y(0)-ty:.1f}" rx="4" fill="var(--s1)"/>'
                 f'<rect x="{x:.1f}" y="{Y(0)-5:.1f}" width="{bw}" height="5" fill="var(--s1)"/>'
                 f'<rect x="{x-8:.1f}" y="{T}" width="{bw+16}" height="{PH}" fill="transparent"/></g>')
        p.append(f'<text class="catlabel" x="{cx:.1f}" y="{H-B+21}" text-anchor="middle">{lbl} МВт</text>')
        if i in (0, len(data)-1):
            p.append(f'<text class="dlabel" x="{cx:.1f}" y="{ty-8:.1f}" text-anchor="middle">{v}</text>')
    yp = Y(300)
    p.append(f'<line x1="{L+slot*2.5:.1f}" y1="{yp:.1f}" x2="{W-R-4}" y2="{yp:.1f}" stroke="var(--s2)" stroke-width="2" stroke-dasharray="0"/>')
    p.append(f'<text class="dlabel" x="{L+slot*2.6:.1f}" y="{yp-9:.1f}" style="fill:var(--ink-2);font-size:11px">плато ≈ 300 млн ₽/МВт начиная с 5 МВт</text>')
    p.append(f'<line x1="{L}" y1="{Y(0):.1f}" x2="{W-R}" y2="{Y(0):.1f}" stroke="var(--hair-2)" stroke-width="1"/>')
    p.append(f'<text class="axis" x="{L-10}" y="{T-12}" text-anchor="end" style="fill:var(--ink-2)">млн ₽</text>')
    p.append('</svg>')
    return "\n".join(p)

out = dict(prices=chart_prices(), premium=chart_premium(), tornado=chart_tornado(), scale=chart_scale())
json.dump(out, open('svg.json','w'), ensure_ascii=False)
print("готово:", {k: len(v) for k,v in out.items()})
