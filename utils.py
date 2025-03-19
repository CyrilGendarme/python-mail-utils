from datetime import datetime
import email
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import imaplib
import pytz
from typing import Callable, List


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


def get_current_utc_time(timezone: str = "Europe/Brussels") -> datetime:
    current_tz = pytz.timezone(timezone)
    current_time = datetime.now(current_tz)
    return current_time.astimezone(pytz.utc)


def search_emails(mail: imaplib.IMAP4_SSL, search_criterion: str) -> List[bytes]:
    """
    Search for emails in a mailbox based on the given search criterion.

    Args:
        mail (imaplib.IMAP4_SSL): The connection object to the IMAP server.
        search_criterion (str): The search query string (e.g., 'SINCE "18-Mar-2025"').

    Returns:
        List[bytes]: A list of email IDs that match the search criterion.
    """
    status, messages = mail.search(None, search_criterion)
    if status != "OK":
        print(f"Failed to search emails with criterion: {search_criterion}")
        return []

    return messages[0].split()


def fetch_email(
    mail: imaplib.IMAP4_SSL, email_id: bytes
) -> email.message.Message | None:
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


def check_and_delete_mails(
    imap_server: str,
    email_address: str,
    email_password: str,
    box_name: str,
    condition_function: Callable,
    condition_function_args: dict,
    search_criterion_prefilter: str = "",
):
    """
    Connects to an IMAP server, checks recent emails, and deletes those that meet certain conditions.

    Args:
        imap_server (str): The IMAP server address.
        email_address (str): The email address to log in.
        email_password (str): The email account password.
        box_name (str): The inbox or folder to check for emails.
        condition_function (Callable): Function to determine whether an email should be deleted.
        condition_function_args (dict): Arguments for the condition function (like mails_db).
        search_criterion_prefilter (str): Additional search criterion to filter emails before calling condition_function.
    """
    # Connect to the IMAP server using SSL encryption
    with imaplib.IMAP4_SSL(imap_server) as mail:

        mail.login(email_address, email_password)
        mail.select(box_name)

        # Prefilter, to avoid fetching all emails
        email_ids = search_emails(mail, search_criterion_prefilter)

        if not email_ids:
            print("No emails found.")
            return

        for email_id in email_ids:
            try:
                msg = fetch_email(mail, email_id)

                if not msg:
                    continue

                # Delete the email if conditions are met
                if condition_function(msg, condition_function_args):
                    delete_email(mail, email_id)
                    print(f"Deleted email: {msg}")

            except Exception as e:
                print(f"Error fetching email with ID {email_id}: {e}")

        mail.logout()
