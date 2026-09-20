# -*- coding: utf-8 -*-
E = lambda s: str(s).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def n(v,d=1): return f"{v:,.{d}f}".replace(',',' ').replace('.',',')

def chart_ticket():
    rows = [
        ("Вклад\nв банке", 48.0, "var(--s3)", False),
        ("GPU, 1 МВт\nпессимист.", 12.3, "var(--r4)", True),
        ("GPU, 1 МВт\nбазовый", 24.6, "var(--r4)", True),
        ("GPU, 10 МВт\nбазовый", 38.1, "var(--s2)", True),
        ("GPU, 10 МВт\nоптимист.", 56.7, "var(--s1)", True),
    ]
    W,H = 720, 300
    L,R,T,B = 20, 20, 24, 56
    PW = W-L-R
    ymax = 62
    bw = 84; gap = (PW - bw*len(rows))/(len(rows)+1)
    Y = lambda v: T + (1-v/ymax)*(H-T-B)
    base = Y(0)
    p=[f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Итог через 5 лет на вложенные 30 миллионов рублей">']
    for t in [0,10,20,30,40,50,60]:
        y=Y(t)
        p.append(f'<line x1="{L}" y1="{y:.1f}" x2="{W-R}" y2="{y:.1f}" stroke="var(--hair)" stroke-width="1"/>')
        p.append(f'<text class="axis" x="{L+2}" y="{y-4:.1f}" text-anchor="start">{t} млн ₽</text>')
    dep_y = Y(48.0)
    p.append(f'<line x1="{L}" y1="{dep_y:.1f}" x2="{W-R}" y2="{dep_y:.1f}" stroke="var(--s3)" stroke-width="1.5" stroke-dasharray="4 3"/>')
    for i,(label,val,col,risky) in enumerate(rows):
        cx = L + gap*(i+1) + bw*i + bw/2
        x = cx-bw/2; ty=Y(val)
        p.append(f'<g class="mark"><title>{E(label)}: {n(val)} млн ₽ через 5 лет</title>')
        p.append(f'<rect x="{x:.1f}" y="{ty:.1f}" width="{bw}" height="{base-ty:.1f}" rx="4" fill="{col}"/>')
        p.append(f'<rect x="{x-6:.1f}" y="{T}" width="{bw+12}" height="{H-T-B}" fill="transparent"/></g>')
        p.append(f'<text class="dlabel" x="{cx:.1f}" y="{ty-8:.1f}" text-anchor="middle">{n(val)}</text>')
        for li,line in enumerate(label.split('\n')):
            p.append(f'<text class="catlabel" x="{cx:.1f}" y="{H-B+18+li*14}" text-anchor="middle">{E(line)}</text>')
    p.append(f'<line x1="{L}" y1="{base:.1f}" x2="{W-R}" y2="{base:.1f}" stroke="var(--hair-2)" stroke-width="1"/>')
    p.append('</svg>')
    return "\n".join(p)

import json
d = json.load(open('svg.json'))
d['ticket'] = chart_ticket()
json.dump(d, open('svg.json','w'), ensure_ascii=False)
print("готово, длина:", len(d['ticket']))


def chart_partner():
    rows = [
        ("Своя стройка\n350 ₽/час", 38.1, "var(--s2)"),
        ("Партнёр+оптика\n350 ₽/час", 41.9, "var(--s1)"),
        ("Партнёр+оптика\n450 ₽/час", 54.5, "var(--s1)"),
    ]
    W,H = 520, 300
    L,R,T,B = 20, 20, 24, 56
    PW = W-L-R
    ymax = 62
    bw = 108; gap = (PW - bw*len(rows))/(len(rows)+1)
    Y = lambda v: T + (1-v/ymax)*(H-T-B)
    base = Y(0)
    p=[f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Партнёрская площадка: итог на 30 миллионов рублей через 5 лет">']
    for t in [0,10,20,30,40,50,60]:
        y=Y(t)
        p.append(f'<line x1="{L}" y1="{y:.1f}" x2="{W-R}" y2="{y:.1f}" stroke="var(--hair)" stroke-width="1"/>')
        p.append(f'<text class="axis" x="{L+2}" y="{y-4:.1f}" text-anchor="start">{t} млн ₽</text>')
    dep_y = Y(48.0)
    p.append(f'<line x1="{L}" y1="{dep_y:.1f}" x2="{W-R}" y2="{dep_y:.1f}" stroke="var(--s3)" stroke-width="1.5" stroke-dasharray="4 3"/>')
    for i,(label,val,col) in enumerate(rows):
        cx = L + gap*(i+1) + bw*i + bw/2
        x = cx-bw/2; ty=Y(val)
        p.append(f'<g class="mark"><title>{E(label.replace(chr(10)," "))}: {n(val)} млн ₽ через 5 лет</title>')
        p.append(f'<rect x="{x:.1f}" y="{ty:.1f}" width="{bw}" height="{base-ty:.1f}" rx="4" fill="{col}"/>')
        p.append(f'<rect x="{x-6:.1f}" y="{T}" width="{bw+12}" height="{H-T-B}" fill="transparent"/></g>')
        p.append(f'<text class="dlabel" x="{cx:.1f}" y="{ty-8:.1f}" text-anchor="middle">{n(val)}</text>')
        for li,line in enumerate(label.split(chr(10))):
            p.append(f'<text class="catlabel" x="{cx:.1f}" y="{H-B+18+li*14}" text-anchor="middle">{E(line)}</text>')
    p.append(f'<line x1="{L}" y1="{base:.1f}" x2="{W-R}" y2="{base:.1f}" stroke="var(--hair-2)" stroke-width="1"/>')
    p.append("</svg>")
    return "\n".join(p)

import json
d = json.load(open('svg.json'))
d['partner'] = chart_partner()
json.dump(d, open('svg.json','w'), ensure_ascii=False)
print("chart_partner готов, длина:", len(d['partner']))
