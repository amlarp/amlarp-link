"""
Gmail auto-reply: when an email from WATCH_SENDER arrives, reply "send all".

Setup:
  1. Turn on 2-Step Verification on the Gmail account.
  2. Create an App Password: https://myaccount.google.com/apppasswords
  3. Set env vars, then run:  python auto_reply.py
       GMAIL_USER=<your gmail address>
       GMAIL_APP_PASSWORD=<16-char app password>
       WATCH_SENDER=<address to watch>     (optional, defaults to misiumajos@gmail.com)
       REPLY_TEXT="send all"                 (optional)
       POLL_SECONDS=60                     (optional)
       DELAY_MIN=60 / DELAY_MAX=90         (optional, random wait before each reply)
"""
import email
import imaplib
import os
import random
import smtplib
import sys
import time
from email.message import EmailMessage
from email.utils import parseaddr

GMAIL_USER = os.environ.get("GMAIL_USER", "")
APP_PASSWORD = os.environ.get("GMAIL_APP_PASSWORD", "")
WATCH_SENDER = os.environ.get("WATCH_SENDER", "misiumajos@gmail.com").lower()
REPLY_TEXT = os.environ.get("REPLY_TEXT", "send all")
POLL_SECONDS = int(os.environ.get("POLL_SECONDS", "60"))
DELAY_MIN = int(os.environ.get("DELAY_MIN", "60"))
DELAY_MAX = int(os.environ.get("DELAY_MAX", "90"))

# Marker header on our own replies so we never reply to them (prevents a loop
# when the watched sender is your own address).
MARKER = "X-Auto-Reply-Bot"


def send_reply(original):
    subject = original.get("Subject", "")
    if not subject.lower().startswith("re:"):
        subject = "Re: " + subject
    msg = EmailMessage()
    msg["From"] = GMAIL_USER
    msg["To"] = parseaddr(original.get("Reply-To") or original.get("From"))[1]
    msg["Subject"] = subject
    msg[MARKER] = "1"
    msg["Auto-Submitted"] = "auto-replied"
    if original.get("Message-ID"):
        msg["In-Reply-To"] = original["Message-ID"]
        msg["References"] = (original.get("References", "") + " " + original["Message-ID"]).strip()
    msg.set_content(REPLY_TEXT)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
        s.login(GMAIL_USER, APP_PASSWORD)
        s.send_message(msg)


def check_once():
    with imaplib.IMAP4_SSL("imap.gmail.com") as imap:
        imap.login(GMAIL_USER, APP_PASSWORD)
        imap.select("INBOX")
        _, data = imap.search(None, "UNSEEN", "FROM", f'"{WATCH_SENDER}"')
        for num in data[0].split():
            _, msg_data = imap.fetch(num, "(BODY.PEEK[HEADER])")
            headers = email.message_from_bytes(msg_data[0][1])
            sender = parseaddr(headers.get("From", ""))[1].lower()
            imap.store(num, "+FLAGS", "\\Seen")
            if sender != WATCH_SENDER or headers.get(MARKER):
                continue
            wait = random.randint(DELAY_MIN, DELAY_MAX)
            print(f"New mail: {headers.get('Subject', '(no subject)')}. Replying in {wait}s.", flush=True)
            time.sleep(wait)
            send_reply(headers)
            print(f"Replied '{REPLY_TEXT}' to: {headers.get('Subject', '(no subject)')}", flush=True)


def main():
    if not GMAIL_USER or not APP_PASSWORD:
        sys.exit("Set GMAIL_USER and GMAIL_APP_PASSWORD first.")
    print(f"Watching for mail from {WATCH_SENDER}, every {POLL_SECONDS}s. Ctrl+C to stop.", flush=True)
    while True:
        try:
            check_once()
        except Exception as e:  # keep running through network blips
            print(f"Error: {e}", flush=True)
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()
