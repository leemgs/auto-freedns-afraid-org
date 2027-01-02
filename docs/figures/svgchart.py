#!/usr/bin/env python3
"""Dependency-free SVG charts for docs (GitHub md <img> and HTML pages).
Usage in a generator script:
    import sys; sys.path.insert(0, '/home/claude/work/tools'); import svgchart as S
    S.save('docs/figures/x.svg', S.bars('Title', ['a','b'], [3,5], unit='건', source='docs/foo.md §2'))
Charts: bars (vertical), hbars (horizontal, good for long Korean labels), donut, line, stacked (100% bar), kpis (number cards).
All charts: viewBox-based (responsive), <title>/<desc> for accessibility, light/dark aware via prefers-color-scheme,
no metadata, system fonts. Values must come from the repo; pass source= to print the source under the chart."""
from html import escape as E
PAL = ['#2563eb', '#16a34a', '#f59e0b', '#dc2626', '#7c3aed', '#0891b2', '#db2777', '#65a30d', '#ea580c', '#475569']
STYLE = """<style>
text{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans KR','Malgun Gothic',sans-serif;fill:#1f2937}
.t{font-size:16px;font-weight:700}.s{font-size:11px;fill:#6b7280}.l{font-size:12px}.v{font-size:12px;font-weight:600}
.k{font-size:26px;font-weight:800}.ax{stroke:#d1d5db;stroke-width:1}.bg{fill:#ffffff}.card{fill:#f3f4f6}
@media (prefers-color-scheme: dark){text{fill:#e5e7eb}.s{fill:#9ca3af}.ax{stroke:#4b5563}.bg{fill:#0d1117}.card{fill:#161b22}}
</style>"""
def _wrap(w, h, title, body, source=None, desc=''):
    src = f'<text class="s" x="12" y="{h-8}">근거/Source: {E(source)}</text>' if source else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-labelledby="t d">'
            f'<title id="t">{E(title)}</title><desc id="d">{E(desc or title)}</desc>{STYLE}'
            f'<rect class="bg" width="{w}" height="{h}" rx="10"/><text class="t" x="12" y="26">{E(title)}</text>{body}{src}</svg>')
def _fmt(v): return f'{v:,.0f}' if float(v).is_integer() else f'{v:,.2f}'.rstrip('0').rstrip('.')
def bars(title, labels, values, unit='', source=None, w=720, h=320, colors=None):
    n = len(values); top, bot, left = 50, 60, 40; ph = h - top - bot; mx = max(values) or 1
    bw = (w - left - 20) / n; out = [f'<line class="ax" x1="{left}" y1="{top+ph}" x2="{w-10}" y2="{top+ph}"/>']
    for i, (lab, v) in enumerate(zip(labels, values)):
        bh = ph * v / mx; x = left + i * bw + bw * 0.15; y = top + ph - bh; c = (colors or PAL)[i % len(colors or PAL)]
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw*0.7:.1f}" height="{bh:.1f}" rx="4" fill="{c}"><title>{E(str(lab))}: {_fmt(v)}{E(unit)}</title></rect>')
        out.append(f'<text class="v" x="{x+bw*0.35:.1f}" y="{y-5:.1f}" text-anchor="middle">{_fmt(v)}{E(unit)}</text>')
        out.append(f'<text class="l" x="{x+bw*0.35:.1f}" y="{top+ph+18}" text-anchor="middle">{E(str(lab))}</text>')
    return _wrap(w, h, title, ''.join(out), source, f'{title}: ' + ', '.join(f'{l} {_fmt(v)}{unit}' for l, v in zip(labels, values)))
def hbars(title, labels, values, unit='', source=None, w=720, colors=None, labw=220):
    row = 30; top = 46; h = top + row * len(values) + 34; mx = max(values) or 1; pw = w - labw - 90; out = []
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = top + i * row; bl = pw * v / mx; c = (colors or PAL)[i % len(colors or PAL)]
        out.append(f'<text class="l" x="{labw-8}" y="{y+17}" text-anchor="end">{E(str(lab))}</text>')
        out.append(f'<rect x="{labw}" y="{y+4}" width="{max(bl,1):.1f}" height="{row-10}" rx="4" fill="{c}"><title>{E(str(lab))}: {_fmt(v)}{E(unit)}</title></rect>')
        out.append(f'<text class="v" x="{labw+bl+6:.1f}" y="{y+18}">{_fmt(v)}{E(unit)}</text>')
    return _wrap(w, h, title, ''.join(out), source, f'{title}: ' + ', '.join(f'{l} {_fmt(v)}{unit}' for l, v in zip(labels, values)))
def donut(title, labels, values, source=None, w=720, h=300, colors=None, center=None):
    import math
    tot = sum(values) or 1; cx, cy, r, rw = 150, 165, 95, 34; a = -math.pi / 2; out = []
    for i, v in enumerate(values):
        c = (colors or PAL)[i % len(colors or PAL)]; f = v / tot
        if f >= 0.9999: out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c}" stroke-width="{rw}"/>'); continue
        b = a + 2 * math.pi * f; large = 1 if f > 0.5 else 0
        x1, y1, x2, y2 = cx + r * math.cos(a), cy + r * math.sin(a), cx + r * math.cos(b), cy + r * math.sin(b)
        if v: out.append(f'<path d="M{x1:.1f},{y1:.1f} A{r},{r} 0 {large} 1 {x2:.1f},{y2:.1f}" fill="none" stroke="{c}" stroke-width="{rw}"><title>{E(str(labels[i]))}: {_fmt(v)} ({f:.0%})</title></path>')
        a = b
    out.append(f'<text class="k" x="{cx}" y="{cy+9}" text-anchor="middle">{E(center if center is not None else _fmt(tot))}</text>')
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = 70 + i * 26; c = (colors or PAL)[i % len(colors or PAL)]
        out.append(f'<rect x="300" y="{y-11}" width="14" height="14" rx="3" fill="{c}"/><text class="l" x="322" y="{y}">{E(str(lab))} — {_fmt(v)} ({v/tot:.0%})</text>')
    h = max(h, 90 + 26 * len(values))
    return _wrap(w, h, title, ''.join(out), source, f'{title}: ' + ', '.join(f'{l} {_fmt(v)}' for l, v in zip(labels, values)))
def line(title, xlabels, series, unit='', source=None, w=720, h=320):
    """series: dict name -> list of values (None = gap)"""
    top, bot, left = 50, 60, 50; ph = h - top - bot; pw = w - left - 30
    vals = [v for s in series.values() for v in s if v is not None]; mx = max(vals) or 1; mn = min(0, min(vals)); n = len(xlabels)
    X = lambda i: left + (pw * i / max(1, n - 1)); Y = lambda v: top + ph - ph * (v - mn) / ((mx - mn) or 1)
    out = [f'<line class="ax" x1="{left}" y1="{top+ph}" x2="{left+pw}" y2="{top+ph}"/>']
    for i, lab in enumerate(xlabels): out.append(f'<text class="l" x="{X(i):.1f}" y="{top+ph+18}" text-anchor="middle">{E(str(lab))}</text>')
    for k, (name, s) in enumerate(series.items()):
        c = PAL[k % len(PAL)]; pts = [(X(i), Y(v), v) for i, v in enumerate(s) if v is not None]
        out.append(f'<polyline fill="none" stroke="{c}" stroke-width="2.5" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y, _ in pts)}"/>')
        for x, y, v in pts: out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{c}"><title>{E(name)}: {_fmt(v)}{E(unit)}</title></circle><text class="v" x="{x:.1f}" y="{y-7:.1f}" text-anchor="middle">{_fmt(v)}</text>')
        out.append(f'<rect x="{left+k*150}" y="34" width="12" height="4" fill="{c}"/><text class="s" x="{left+k*150+16}" y="40">{E(name)}</text>')
    return _wrap(w, h, title, ''.join(out), source)
def stacked(title, labels, values, source=None, w=720, h=130, colors=None):
    tot = sum(values) or 1; x = 12; pw = w - 24; out = []
    for i, (lab, v) in enumerate(zip(labels, values)):
        ww = pw * v / tot; c = (colors or PAL)[i % len(colors or PAL)]
        if v: out.append(f'<rect x="{x:.1f}" y="42" width="{ww:.1f}" height="30" fill="{c}"><title>{E(str(lab))}: {_fmt(v)} ({v/tot:.0%})</title></rect>')
        if ww > 60: out.append(f'<text class="v" x="{x+ww/2:.1f}" y="62" text-anchor="middle" style="fill:#fff">{v/tot:.0%}</text>')
        out.append(f'<rect x="{12+i*140}" y="84" width="12" height="12" rx="2" fill="{c}"/><text class="s" x="{28+i*140}" y="94">{E(str(lab))} {_fmt(v)}</text>')
        x += ww
    return _wrap(w, h, title, ''.join(out), source)
def kpis(title, items, source=None, w=720):
    """items: list of (big_value, label) ; up to 4 per row"""
    per = min(4, len(items)); cw = (w - 24 - (per - 1) * 10) / per; rows = (len(items) + per - 1) // per; h = 46 + rows * 92 + 26; out = []
    for i, (val, lab) in enumerate(items):
        r, c = divmod(i, per); x = 12 + c * (cw + 10); y = 42 + r * 92
        out.append(f'<rect class="card" x="{x:.1f}" y="{y}" width="{cw:.1f}" height="82" rx="10"/><text class="k" x="{x+14:.1f}" y="{y+40}" style="fill:{PAL[i%len(PAL)]}">{E(str(val))}</text><text class="l" x="{x+14:.1f}" y="{y+64}">{E(str(lab))}</text>')
    return _wrap(w, h, title, ''.join(out), source)
def save(path, svg):
    import os; os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    open(path, 'w', encoding='utf-8').write(svg + '\n')
if __name__ == '__main__':
    save('/tmp/svgdemo/a.svg', bars('데모 막대', ['가', '나', '다'], [3, 7, 5], '건', 'demo'))
    save('/tmp/svgdemo/b.svg', donut('데모 도넛', ['완료', '진행', '미해결'], [8, 3, 1], 'demo'))
    save('/tmp/svgdemo/c.svg', kpis('KPI', [('42', '레포'), ('301', '다이어그램'), ('0', '비밀값')], 'demo'))
    save('/tmp/svgdemo/d.svg', hbars('가로', ['아주 긴 한국어 라벨 하나', '둘'], [10, 4], '개'))
    save('/tmp/svgdemo/e.svg', line('선', ['r1', 'r2', 'r3'], {'A': [1, 3, 2], 'B': [2, None, 4]}))
    save('/tmp/svgdemo/f.svg', stacked('스택', ['OK', 'Fix'], [46, 5]))
    print('ok')
