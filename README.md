# parking test

[![Daily parking](https://github.com/Soevejen47/parking/actions/workflows/daily-parking.yml/badge.svg)](https://github.com/Soevejen47/parking/actions/workflows/daily-parking.yml)

Small Python automation that registers one or more license plates on a
daily web form. Runs unattended via GitHub Actions every morning.
test

## How it works

1. Opens the operator's start page in headless Chromium.
2. Accepts the cookie banner if shown.
3. Logs in with credentials from environment variables.
4. Follows the day's one-time registration link to a third-party permit
   portal (the link's token changes daily, so the script reads its `href`
   dynamically -- nothing is hardcoded).
5. Submits the portal form once per `PLATE:receipt-email` entry.
6. Prints one result line per car (`car 1`, `car 2`, ... in `REGISTRATIONS`
   order); exits non-zero if any car failed. Plates and emails are never
   printed, because the Actions log of a public repo is public.

## Requirements

- Python 3.10 or newer
- Chromium (installed by Playwright on first run)
- An account on the operator's site

## Setup

```powershell
git clone https://github.com/Soevejen47/parking.git
cd parking

python -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
playwright install chromium

Copy-Item .env.example .env
notepad .env   # fill in real values
```

On macOS / Linux, replace the venv activation with
`source .venv/bin/activate` and `Copy-Item` with `cp`.

## Run

```powershell
python parking.py
```

Leave `HEADLESS=0` in `.env` the first time so you can watch the browser.
Flip it to `1` once it works.

## Environment variables

| Variable         | Required | Default | Description                                           |
| ---------------- | -------- | ------- | ----------------------------------------------------- |
| `LOGIN_EMAIL`    | yes      | -       | Account login email                                   |
| `LOGIN_PASSWORD` | yes      | -       | Account password                                      |
| `REGISTRATIONS`  | yes      | -       | One or more `PLATE:receipt-email` entries (see below) |
| `HEADLESS`       | no       | `0`     | `1` to hide the browser window                        |
| `TIMEOUT_MS`     | no       | `20000` | Per-action Playwright timeout, in ms                  |
| `MAX_ATTEMPTS`   | no       | `2`     | Tries on timeouts; waits 30 s, 60 s, ... (workflow: 8) |

### REGISTRATIONS format

Comma- or newline-separated `PLATE:email` pairs. The email per entry is the
address the operator sends the receipt to -- it does not have to match
`LOGIN_EMAIL`. Lines starting with `#` are skipped.

```
REGISTRATIONS=AB12345:alice@example.com,CD67890:bob@example.com
```

You can also use newlines inside a single secret value:

```
AB12345:alice@example.com
CD67890:bob@example.com
# spare car, disabled for now
# EF99999:alice@example.com
```

## Scheduling on GitHub Actions

The permit only covers the day you register it, so the workflow at
[.github/workflows/daily-parking.yml](.github/workflows/daily-parking.yml)
runs every 30 minutes, all day (`12,42 * * * *`). GitHub fires scheduled
triggers late, sometimes by many hours, so no fixed time is safe: a
trigger meant for 00:12 has fired at 23:05 the next evening.

A `check` job guards every run. The first trigger after Danish midnight
registers the car; every later trigger that day sees the successful
registration and skips the work, so the car is registered at most once
per day. The guard uses the Danish calendar day, so daylight saving time
needs no change.

Add these in **Settings -> Secrets and variables -> Actions -> Secrets**:

| Name             | Value                                       |
| ---------------- | ------------------------------------------- |
| `LOGIN_EMAIL`    | your account email                          |
| `LOGIN_PASSWORD` | your account password                       |
| `REGISTRATIONS`  | `PLATE:email,PLATE:email,...` (see above)   |

Trigger a one-off run from **Actions -> Daily parking -> Run workflow**
to verify your secrets before relying on the schedule.

For local-only use on Windows, Task Scheduler works too: run
`python C:\path\to\parking.py` daily with the working directory set to the
project folder so `.env` is loaded.

## Troubleshooting

- **`LOGIN_EMAIL is empty`** -- the secret/env var isn't set or is blank.
  Check **Settings -> Secrets and variables -> Actions** on GitHub, or
  your local `.env`.
- **`Bad REGISTRATIONS entry ...`** -- format error. Each entry is
  `PLATE:email`, separated by commas or newlines. Plates have no colons,
  but emails do not either -- it's safe to split on the first `:`.
- **All attempts timed out** -- the login form or portal didn't respond.
  Bump `TIMEOUT_MS` (e.g. `30000`) and try again. If the operator changed
  its markup, look for the recent change in `parking.py`.
- **One plate fails, others succeed** -- the script keeps going after
  per-plate errors. Check the summary at the bottom of the Actions log.
- **Workflow not running on schedule** -- GitHub disables scheduled
  workflows on public repos that have had no activity for 60 days. The
  workflow re-enables itself after every registration to prevent that.
  If it stopped anyway, enable it again under **Actions -> Daily parking**.

## Safety notes

- Never commit `.env` -- it is gitignored.
- Secrets and any string that matches a secret are auto-masked in
  workflow logs by GitHub.
- If you rotate the password, update both `.env` (local) and the
  matching GitHub Actions secret.

## Files

- `parking.py` -- the script
- `test_parking.py` -- checks for the config parser (`python test_parking.py`)
- `requirements.txt` -- pinned Python deps
- `.env.example` -- template for your secrets
- `.gitignore` -- excludes `.env`, virtualenvs, caches
- `.github/workflows/daily-parking.yml` -- daily scheduled run
- `LICENSE` -- MIT

## License

MIT -- see [LICENSE](LICENSE).
