<p align="center">
  <img src="assets/repo-logo.svg" alt="auto-freedns-afraid-org logo" width="100%">
</p>

# auto-freedns-afraid-org

> 📊 **Docs & visual dashboard:** [docs/README.md](docs/README.md) — repository dashboard, the two script flows and the install/check steps generated from this repository's own files.

Automatically log-in for account and sub-domain at freedns.afraid.org

Two small Bash scripts, meant to be run from cron, that keep a
[freedns.afraid.org](https://freedns.afraid.org/) account and its dynamic
sub-domain alive:

- `afraid-autoip.sh` calls the FreeDNS dynamic update URL with your update
  token, so the sub-domain points to the machine's current public IP address.
- `afraid-autologin.sh` performs a login request with your account ID and
  password (a single HEAD request) and prints the HTTP code and redirect URL,
  so the account is refreshed regularly.

## Files

```
.
├── afraid-autoip.sh      # dynamic DNS update (wget, uses TOKEN_KEY)
├── afraid-autologin.sh   # account auto-login (curl, uses ID / PASS)
├── assets/repo-logo.svg  # README banner
└── LICENSE               # GPL-2.0
```

## Requirements

- Linux with `bash` and `cron`
- `wget` (for `afraid-autoip.sh`)
- `curl` (for `afraid-autologin.sh`)
- A freedns.afraid.org account with a dynamic sub-domain

## Configuration

Both scripts are configured by editing the variables at the top of each file.
The repository only contains placeholders (`xxxx...`); never commit your real
values.

| Script | Variable | Meaning |
|---|---|---|
| `afraid-autoip.sh` | `TOKEN_KEY` | the update token of your sub-domain (the part after `update.php?` in the update URL shown on the FreeDNS *Dynamic DNS* page) |
| `afraid-autologin.sh` | `ID` | your FreeDNS login ID |
| `afraid-autologin.sh` | `PASS` | your FreeDNS password |

`ID` and `PASS` are sent as URL query parameters, so values containing
characters such as `&`, `#`, `+` or spaces must be URL-encoded.

## Installation

Step 1:
Copy the script files to the `/etc/script/` folder and set your own values.
```bash
$ sudo mkdir -p /etc/script/
$ sudo cp afraid-autoip.sh afraid-autologin.sh /etc/script/
$ sudo vi /etc/script/afraid-autoip.sh
  - Set TOKEN_KEY to your sub-domain's update token.
$ sudo vi /etc/script/afraid-autologin.sh
  - Set ID and PASS to your account ID and password.
$ sudo chmod 700 /etc/script/*.sh   # the files contain credentials
```

Step 2:
Please edit the `/etc/crontab` file for cron tasks.
```bash
$ sudo vi /etc/crontab
##### 2013-05-16: Refresh your login-in ID and IP address of your sub-domain at freedns.afraid.org
30 * * * * root /etc/script/afraid-autoip.sh
30 * * * * root /etc/script/afraid-autologin.sh
```

## Usage / testing

You can run each script by hand to check your settings:

```bash
$ sudo /etc/script/afraid-autologin.sh
* HTTP_CODE: ...
* REDIRECT_URL: ...
* URL_EFFECTIVE: ...
```

If `REDIRECT_URL` is empty, the auto login failed (check `ID` / `PASS`).

`afraid-autoip.sh` runs `wget` quietly in the background, waits 5 seconds and
then deletes the downloaded `update.php?...` response file from the current
directory (for cron jobs this is the home directory of the user running them).

There is no automated test suite; a syntax check is:

```bash
$ bash -n afraid-autoip.sh && bash -n afraid-autologin.sh
```

## License

GNU General Public License v2.0 — see [LICENSE](LICENSE).
