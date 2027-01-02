#!/usr/bin/env python3
"""Regenerate the SVG figures in docs/figures/ (run: python3 docs/figures/make_figures.py).

Numbers are read from this repository's own files: afraid-autoip.sh,
afraid-autologin.sh, README.md, LICENSE and the file list (excluding docs/ and .git).
Uses the vendored svgchart.py (standard library only).
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
import svgchart as S
from svgchart import E

BLUE, GREEN, AMBER, RED, GREY, PURPLE, CYAN, PINK = '#2563eb', '#16a34a', '#d97706', '#dc2626', '#64748b', '#7c3aed', '#0891b2', '#db2777'
EXTRA = ('<style>.pt{font-size:13px;font-weight:700}.tag{font-size:10px;fill:#6b7280}'
         '.big{font-size:26px;font-weight:800}.kl{font-size:12px}'
         '.mono{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:10px}'
         '@media (prefers-color-scheme: dark){.tag{fill:#9ca3af}}</style>')
ARROW = ('<defs><marker id="ar" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">'
         '<path d="M0,0 L6,3 L0,6 z" fill="#64748b"/></marker></defs>')


def _read(rel):
    return open(os.path.join(ROOT, rel), encoding='utf-8').read()


def _nl(rel):
    return _read(rel).count('\n')


def _files():
    out = []
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if not (base == ROOT and d in ('docs', '.git'))]
        for f in files:
            out.append(os.path.relpath(os.path.join(base, f), ROOT).replace(os.sep, '/'))
    return sorted(out)


FILES = _files()
SCRIPTS = ['afraid-autoip.sh', 'afraid-autologin.sh']
LINES = {s: _nl(s) for s in SCRIPTS}
README = _read('README.md')
CRON = [l.strip() for l in README.splitlines() if l.strip().startswith('30 * * * *')]
STARS = 7


def dashboard():
    W = 760
    kpis = [
        (str(len(FILES)), '저장소 파일', 'docs/·.git 제외 실측'),
        ('2', 'Bash 스크립트', f'autoip {LINES[SCRIPTS[0]]}줄 · autologin {LINES[SCRIPTS[1]]}줄'),
        ('3', '자격 변수', 'TOKEN_KEY · ID · PASS (xxxx)'),
        (str(STARS), 'GitHub stars', 'gh repo view 실측'),
        ('매시 30분', 'cron 주기', "README: '30 * * * *' 두 줄"),
        ('wget · curl', '사용 도구', 'autoip=wget · autologin=curl HEAD'),
        ('0', '자동 테스트', 'README: no automated test suite'),
        ('GPL-2.0', '라이선스', 'LICENSE (GNU GPL v2.0)'),
    ]
    colors = [BLUE, PURPLE, CYAN, GREEN, AMBER, PINK, RED, GREY]
    o = [EXTRA]
    y = 44
    per, gap = 4, 10
    cw = (W - 28 - (per - 1) * gap) / per
    for i, (val, lab, tag) in enumerate(kpis):
        r, c = divmod(i, per)
        x = 14 + c * (cw + gap)
        yy = y + r * 84
        col = colors[i % len(colors)]
        o.append(f'<rect class="card" x="{x:.1f}" y="{yy}" width="{cw:.1f}" height="74" rx="10"/>'
                 f'<rect x="{x:.1f}" y="{yy}" width="4" height="74" rx="2" fill="{col}"/>'
                 f'<text class="big" x="{x+12:.1f}" y="{yy+34}" style="fill:{col}">{E(val)}</text>'
                 f'<text class="kl" x="{x+12:.1f}" y="{yy+53}">{E(lab)}</text>'
                 f'<text class="tag" x="{x+12:.1f}" y="{yy+67}">{E(tag)}</text>')
    y += 2 * 84 + 6
    # left: script lines
    o.append(f'<rect class="card" x="14" y="{y}" width="360" height="150" rx="10"/>'
             f'<text class="pt" x="26" y="{y+24}">스크립트별 줄 수와 역할</text>')
    info = [('afraid-autologin.sh', LINES[SCRIPTS[1]], 'FreeDNS 계정 자동 로그인 (curl HEAD 1회)', PURPLE),
            ('afraid-autoip.sh', LINES[SCRIPTS[0]], '서브도메인 IP 갱신 (wget 백그라운드)', BLUE)]
    mx = max(LINES.values())
    for i, (name, n, desc, col) in enumerate(info):
        ry = y + 44 + i * 46
        bw = 180 * n / mx
        o.append(f'<text class="mono" x="26" y="{ry}">{E(name)}</text>'
                 f'<text class="v" x="26+150" y="{ry}" text-anchor="end">{n}줄</text>'
                 f'<rect x="26" y="{ry+6}" width="{max(bw,2):.1f}" height="9" rx="3" fill="{col}"/>'
                 f'<text class="tag" x="26" y="{ry+29}">{E(desc)}</text>')
    o.append(f'<text class="tag" x="26" y="{y+142}">README.md · LICENSE(GPL-2.0) · assets/repo-logo.svg 포함 총 {len(FILES)}개 파일</text>')
    # right: variables
    x2 = 386
    o.append(f'<rect class="card" x="{x2}" y="{y}" width="{W-14-x2}" height="150" rx="10"/>'
             f'<text class="pt" x="{x2+12}" y="{y+24}">설정 변수 (파일 상단에서 직접 수정)</text>')
    vars_ = [('TOKEN_KEY', 'afraid-autoip.sh', 'update URL의 토큰 (update.php? 뒤)', BLUE),
             ('ID', 'afraid-autologin.sh', 'FreeDNS 로그인 ID', PURPLE),
             ('PASS', 'afraid-autologin.sh', 'FreeDNS 비밀번호', PURPLE)]
    for i, (name, file, desc, col) in enumerate(vars_):
        ry = y + 48 + i * 30
        o.append(f'<text class="mono" x="{x2+12}" y="{ry}" style="fill:{col}">{E(name)}</text>'
                 f'<text class="tag" x="{x2+96}" y="{ry}">{E(desc)}</text>'
                 f'<text class="tag" x="{x2+12}" y="{ry+12}">   {E(file)}</text>')
    o.append(f'<text class="tag" x="{x2+12}" y="{y+142}">저장소에는 xxxx 자리표시자만 있고 실제 값은 커밋하지 않습니다.</text>')
    y += 150
    return S._wrap(W, y + 30, 'auto-freedns-afraid-org 저장소 현황 — 스크립트·변수 실측',
                   ''.join(o),
                   'afraid-autoip.sh · afraid-autologin.sh · README.md · LICENSE · 파일 목록 · GitHub stars(gh repo view)',
                   'auto-freedns-afraid-org의 파일 구성, 두 스크립트의 줄 수와 역할, 설정 변수 실측')


def flow():
    W = 760
    o = [EXTRA, ARROW,
         '<text class="s" x="14" y="46">두 스크립트는 서로 독립적으로 cron에서 실행됩니다 — README §Configuration·§Installation 기준.</text>']
    cols = [
        ('afraid-autoip.sh — IP 갱신', BLUE, [
            ('1 · TOKEN_KEY', 'FreeDNS Dynamic DNS 페이지의 update 토큰', ''),
            ('2 · wget 요청', 'wget -q --read-timeout=0.0 --waitretry=5', '--tries=400 --background'),
            ('3 · 요청 URL', 'http://freedns.afraid.org/dynamic/update.php?${TOKEN_KEY}', ''),
            ('4 · 대기 · 정리', 'sleep 5 → rm -f -- "update.php?${TOKEN_KEY}*"', ''),
        ]),
        ('afraid-autologin.sh — 계정 로그인', PURPLE, [
            ('1 · ID / PASS', 'FreeDNS 로그인 ID와 비밀번호', ''),
            ('2 · 요청 URL', 'https://freedns.afraid.org/zc.php?/step=2&from=…', '&action=auth&username=$ID&password=$PASS'),
            ('3 · curl HEAD 1회', 'curl --silent --output /dev/null -I --write-out', 'HTTP_CODE / REDIRECT_URL / URL_EFFECTIVE'),
            ('4 · 결과 확인', 'REDIRECT_URL이 비면 로그인 실패 — 스크립트가 안내 출력', ''),
        ]),
    ]
    cw = (W - 28 - 12) / 2
    for ci, (title, col, steps) in enumerate(cols):
        x = 14 + ci * (cw + 12)
        y = 60
        h = 40 + len(steps) * 68 + 8
        o.append(f'<rect class="card" x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{h}" rx="10"/>'
                 f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="4" rx="2" fill="{col}"/>'
                 f'<text class="pt" x="{x+14:.1f}" y="{y+26}">{E(title)}</text>')
        for si, (st, d1, d2) in enumerate(steps):
            sy = y + 42 + si * 68
            o.append(f'<rect class="card" x="{x+12:.1f}" y="{sy}" width="{cw-24:.1f}" height="58" rx="7"/>'
                     f'<text class="mono" x="{x+20:.1f}" y="{sy+17}" style="fill:{col}">{E(st)}</text>'
                     f'<text class="tag" x="{x+20:.1f}" y="{sy+34}">{E(d1)}</text>'
                     + (f'<text class="tag" x="{x+20:.1f}" y="{sy+48}">{E(d2)}</text>' if d2 else ''))
            if si < len(steps) - 1:
                o.append(f'<line x1="{x+cw/2:.1f}" y1="{sy+58}" x2="{x+cw/2:.1f}" y2="{sy+68}" stroke="#64748b" stroke-width="1.5" marker-end="url(#ar)"/>')
    y2 = 60 + 40 + 4 * 68 + 8 + 14
    o.append(f'<rect class="card" x="14" y="{y2}" width="{W-28}" height="118" rx="10"/>'
             f'<text class="pt" x="30" y="{y2+24}">cron 설정 — README §Installation Step 2 (/etc/crontab)</text>'
             f'<text class="mono" x="30" y="{y2+46}">{E(CRON[0] if CRON else "30 * * * * root /etc/script/afraid-autoip.sh")}</text>'
             f'<text class="mono" x="30" y="{y2+64}">{E(CRON[1] if len(CRON) > 1 else "30 * * * * root /etc/script/afraid-autologin.sh")}</text>'
             f'<text class="tag" x="30" y="{y2+88}">매시 30분에 두 스크립트가 각각 실행됩니다. autoip.sh는 wget 응답 파일을 현재 디렉터리에서 지웁니다</text>'
             f'<text class="tag" x="30" y="{y2+104}">(cron에서는 실행 사용자의 홈 디렉터리). autologin.sh는 URL 질의 값에 &amp; # + 공백이 있으면 URL 인코딩이 필요합니다.</text>')
    return S._wrap(W, y2 + 118 + 28, '두 스크립트 흐름 — IP 갱신(autoip)과 계정 로그인(autologin)',
                   ''.join(o),
                   'afraid-autoip.sh · afraid-autologin.sh · README.md §Configuration·§Installation',
                   'auto-freedns-afraid-org의 두 Bash 스크립트가 cron에서 각각 IP 갱신과 로그인을 수행하는 흐름')


def setup():
    W = 760
    o = [EXTRA, ARROW,
         '<text class="s" x="14" y="46">설치·점검 절차 — README §Installation·§Usage/testing 기준. 자동 테스트는 없고 bash -n 문법 검사만 있습니다.</text>']
    steps = [
        ('1 · 파일 복사', 'sudo mkdir -p /etc/script/ → sudo cp afraid-autoip.sh afraid-autologin.sh /etc/script/', BLUE),
        ('2 · 자격 값 입력', 'vi /etc/script/afraid-autoip.sh (TOKEN_KEY) · vi /etc/script/afraid-autologin.sh (ID, PASS)', PURPLE),
        ('3 · 권한 제한', 'sudo chmod 700 /etc/script/*.sh — 파일에 자격 증명이 들어가므로 소유자만 접근', AMBER),
        ('4 · crontab 등록', '/etc/crontab에 30 * * * * 두 줄 추가 (afraid-autoip.sh · afraid-autologin.sh)', GREEN),
        ('5 · 수동 실행', 'sudo /etc/script/afraid-autologin.sh → HTTP_CODE · REDIRECT_URL · URL_EFFECTIVE 출력 확인', CYAN),
        ('6 · 문법 검사', 'bash -n afraid-autoip.sh && bash -n afraid-autologin.sh', RED),
    ]
    y = 62
    for i, (title, desc, col) in enumerate(steps):
        o.append(f'<rect class="card" x="24" y="{y}" width="712" height="50" rx="9"/>'
                 f'<rect x="24" y="{y}" width="5" height="50" rx="2" fill="{col}"/>'
                 f'<text class="pt" x="40" y="{y+19}">{E(title)}</text>'
                 f'<text class="s" x="40" y="{y+37}">{E(desc)}</text>')
        if i < len(steps) - 1:
            o.append(f'<line x1="380" y1="{y+50}" x2="380" y2="{y+61}" stroke="#64748b" stroke-width="1.8" marker-end="url(#ar)"/>')
        y += 62
    o.append(f'<rect class="card" x="24" y="{y}" width="712" height="96" rx="10"/>'
             f'<rect x="24" y="{y}" width="5" height="96" rx="2" fill="{GREY}"/>'
             f'<text class="pt" x="40" y="{y+22}">주의 사항 (README 명시)</text>'
             f'<text class="s" x="40" y="{y+42}">· 저장소의 값은 모두 xxxx 자리표시자입니다. 실제 TOKEN_KEY·ID·PASS는 절대 커밋하지 않습니다.</text>'
             f'<text class="s" x="40" y="{y+60}">· ID와 PASS는 URL 질의 파라미터로 전달되므로 &amp; # + 공백 등은 URL 인코딩해야 합니다.</text>'
             f'<text class="s" x="40" y="{y+78}">· 두 스크립트의 설정은 파일 상단 변수입니다. 자동 테스트 묶음은 없고 bash -n 검사만 제공합니다.</text>')
    return S._wrap(W, y + 96 + 28, '설치·검증 절차 — 복사 → 자격 입력 → 권한 → cron → 수동 실행 → 문법 검사',
                   ''.join(o),
                   'README.md §Installation·§Usage/testing · afraid-autoip.sh · afraid-autologin.sh',
                   'auto-freedns-afraid-org를 서버 cron에 설치하고 점검하는 절차와 주의 사항')


if __name__ == '__main__':
    S.save(os.path.join(HERE, 'auto-freedns-dashboard.svg'), dashboard())
    S.save(os.path.join(HERE, 'auto-freedns-flow.svg'), flow())
    S.save(os.path.join(HERE, 'auto-freedns-setup.svg'), setup())
    print('wrote 3 SVGs to', HERE)
