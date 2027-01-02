# auto-freedns-afraid-org docs

> `docs/` 진입점. **freedns.afraid.org 계정과 동적 서브도메인을 살아 있게 유지하는 작은 Bash 스크립트 2개** — cron에서 실행해 (1) 서브도메인의 IP를 현재 공인 IP로 갱신하고, (2) 계정에 한 번의 로그인 요청을 보내 계정을 주기적으로 리프레시합니다.

![auto-freedns-afraid-org 저장소 현황: 저장소 파일 5, Bash 스크립트 2개 33줄(autoip 12 · autologin 21), 자격 변수 3개 TOKEN_KEY·ID·PASS, GitHub stars 7, cron 매시 30분, wget·curl 사용, 자동 테스트 0개, 라이선스 GPL-2.0](figures/auto-freedns-dashboard.svg)

<sub>📊 그림은 [`figures/make_figures.py`](figures/make_figures.py)가 저장소 파일을 읽어 생성합니다.</sub>

## 한눈에 보기

| 항목 | 값 | 근거 |
| --- | --: | --- |
| 저장소 파일 | **5** (`docs/`·`.git` 제외) | 파일 목록 실측 |
| 스크립트 | **2개 · 33줄** — `afraid-autoip.sh` 12줄 · `afraid-autologin.sh` 21줄 | `wc -l` |
| 자격 변수 | **3** — `TOKEN_KEY` · `ID` · `PASS` (저장소에는 `xxxx` 자리표시자) | 두 스크립트 상단 |
| cron | **매시 30분** (`30 * * * *`) 두 스크립트 각각 | `README.md` §Installation Step 2 |
| 사용 도구 | `wget`(autoip) · `curl`(autologin, HEAD 1회) | 두 스크립트 |
| 자동 테스트 | **없음** — `bash -n` 문법 검사만 | `README.md` §Usage / testing |
| GitHub stars | **7** | `gh repo view leemgs/auto-freedns-afraid-org` |
| 라이선스 | **GPL-2.0** (`LICENSE`) | `LICENSE` |

## 두 스크립트 흐름

![두 스크립트 흐름: afraid-autoip.sh는 TOKEN_KEY로 wget -q --read-timeout=0.0 --waitretry=5 --tries=400 --background http://freedns.afraid.org/dynamic/update.php?TOKEN_KEY 요청 후 sleep 5 → rm -f 응답 파일, afraid-autologin.sh는 ID/PASS로 zc.php action=auth URL에 curl -I HEAD 1회 요청 후 HTTP_CODE·REDIRECT_URL·URL_EFFECTIVE 출력, REDIRECT_URL이 비면 로그인 실패, /etc/crontab에 매시 30분 두 줄](figures/auto-freedns-flow.svg)

| 스크립트 | 하는 일 | 실제 명령 |
| --- | --- | --- |
| `afraid-autoip.sh` | FreeDNS 동적 업데이트 URL을 `TOKEN_KEY`와 함께 호출해 서브도메인이 현재 공인 IP를 가리키게 함 | `wget -q --read-timeout=0.0 --waitretry=5 --tries=400 --background "http://freedns.afraid.org/dynamic/update.php?${TOKEN_KEY}"` → `sleep 5` → `rm -f -- "update.php?${TOKEN_KEY}*"` |
| `afraid-autologin.sh` | 계정 ID·비밀번호로 로그인 요청 1회(HEAD)를 보내고 결과 HTTP 코드·리다이렉트 URL을 출력 | `curl --silent --output /dev/null -I --write-out "* HTTP_CODE: %{http_code}\n* REDIRECT_URL: %{redirect_url}\n* URL_EFFECTIVE: %{url_effective}\n" "$URL"` — `URL`은 `https://freedns.afraid.org/zc.php?/step=2&from=L3N1YmRvbWFpbi8=&action=auth&username=$ID&password=$PASS` |

`REDIRECT_URL`이 비어 있으면 자동 로그인 실패입니다(`ID`/`PASS` 확인). `afraid-autoip.sh`는 내려받은 `update.php?...` 응답 파일을 현재 디렉터리(cron에서는 실행 사용자의 홈 디렉터리)에서 5초 뒤 삭제합니다.

## 설치와 검증

![설치·검증 절차 6단계: /etc/script에 복사 → 자격 값 입력 → chmod 700 → /etc/crontab 두 줄 등록 → 수동 실행으로 HTTP_CODE·REDIRECT_URL 확인 → bash -n 문법 검사, 주의 사항: 값은 자리표시자만, 실제 값 커밋 금지, ID·PASS URL 인코딩 필요, 자동 테스트 없음](figures/auto-freedns-setup.svg)

```bash
sudo mkdir -p /etc/script/
sudo cp afraid-autoip.sh afraid-autologin.sh /etc/script/
sudo vi /etc/script/afraid-autoip.sh        # TOKEN_KEY 설정
sudo vi /etc/script/afraid-autologin.sh     # ID, PASS 설정
sudo chmod 700 /etc/script/*.sh             # 자격 증명이 들어 있음

# /etc/crontab
30 * * * * root /etc/script/afraid-autoip.sh
30 * * * * root /etc/script/afraid-autologin.sh

# 점검
sudo /etc/script/afraid-autologin.sh
bash -n afraid-autoip.sh && bash -n afraid-autologin.sh
```

## 그림 목록

| 그림 | 보여 주는 내용 | 근거 |
| --- | --- | --- |
| [저장소 현황](figures/auto-freedns-dashboard.svg) | 파일·스크립트·변수·cron 실측 | `afraid-autoip.sh`; `afraid-autologin.sh`; `README.md`; `LICENSE` |
| [스크립트 흐름](figures/auto-freedns-flow.svg) | autoip와 autologin 두 갈래, cron 설정 | 두 스크립트; `README.md` §Configuration·§Installation |
| [설치·검증](figures/auto-freedns-setup.svg) | 6단계 설치와 주의 사항 | `README.md` §Installation·§Usage |

```bash
python3 docs/figures/make_figures.py
```

## 참고 (정확성 메모)

- 저장소에는 `TOKEN_KEY="xxxx…"`, `ID="xxxx@xxxx.com"`, `PASS="xxxxxxx"` 자리표시자만 있습니다. 실제 값은 커밋하지 않고 파일 상단에서 직접 수정합니다.
- `ID`와 `PASS`는 URL 질의 파라미터로 전달되므로 `&`, `#`, `+`, 공백 등이 들어가면 URL 인코딩이 필요합니다.
- `afraid-autoip.sh`의 `wget`은 `--background`로 실행되고 `--tries=400`으로 재시도합니다. `afraid-autologin.sh`의 날짜 주석은 `Apr-15-2020`, `afraid-autoip.sh`는 `May-16-2013`입니다.
- 이 저장소에는 자동 테스트 묶음이 없습니다 (`README.md` 명시). 유일한 오프라인 검사는 `bash -n` 문법 검사입니다.
