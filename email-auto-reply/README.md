# Email auto-reply

Replies "send all" to any new email from `WATCH_SENDER` (default: misiumajos@gmail.com), after a random 60–90 second wait. Python standard library only, nothing to install.

## Run (Windows PowerShell)
```powershell
$env:GMAIL_USER="you@gmail.com"
$env:GMAIL_APP_PASSWORD="xxxx xxxx xxxx xxxx"
python auto_reply.py
```

## Run (Mac/Linux)
```bash
GMAIL_USER=you@gmail.com GMAIL_APP_PASSWORD="xxxx xxxx xxxx xxxx" python3 auto_reply.py
```

Get the app password at https://myaccount.google.com/apppasswords (needs 2-Step Verification on).

Notes
- Only replies to unread mail and marks it read, so each email gets one reply.
- Its own replies carry an `X-Auto-Reply-Bot` header and are skipped, so emailing yourself does not loop.
- Only runs while your computer is on and the script is running.
