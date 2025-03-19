from datetime import datetime, timedelta
import email
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import imaplib
import pytz
from typing import List


def create_multipart_message(
    from_email: str, to_emails: List[str], subject: str, body: str, bcc=False
) -> MIMEMultipart:
    message = MIMEMultipart()
    message["From"] = from_email
    if bcc:
        message["Bcc"] = ", ".join(to_emails)
    else:
        message["To"] = to_emails[0] if to_emails else ""
    message["Subject"] = subject
    message.attach(MIMEText(body, "plain"))
    return message


def get_current_utc_time() -> datetime:
    belgium_tz = pytz.timezone("Europe/Brussels")
    current_time_belgium = datetime.now(belgium_tz)
    return current_time_belgium.astimezone(pytz.utc)


def search_recent_emails(mail: imaplib.IMAP4_SSL, since_str: str) -> List[bytes]:
    status, messages = mail.search(None, f'SINCE "{since_str}"')
    if status != "OK":
        print(f"Failed to search emails since {since_str}")
        return []
    return messages[0].split()


def fetch_email(mail: imaplib.IMAP4_SSL, email_id: bytes):
    status, msg_data = mail.fetch(email_id, "(RFC822)")
    if status != "OK":
        print(f"Failed to fetch email with ID: {email_id}")
        return None

    for response_part in msg_data:
        if isinstance(response_part, tuple):
            msg = email.message_from_bytes(response_part[1])
            return msg
    return None


def parse_email_date(date_str: str) -> datetime:
    if not date_str:
        return None
    date_tuple = email.utils.parsedate_tz(date_str)
    if not date_tuple:
        return None
    timestamp = email.utils.mktime_tz(date_tuple)
    email_date = datetime.utcfromtimestamp(timestamp)
    return pytz.utc.localize(email_date)


def delete_email(mail: imaplib.IMAP4_SSL, email_id: bytes) -> None:
    mail.store(email_id, "+FLAGS", "\\Deleted")
    mail.expunge()
