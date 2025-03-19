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


def check_and_delete_mails(
    imap_server, email_address, email_password, mails_db, condition_function
):
    """
    Connects to an IMAP server, checks recent emails, and deletes those that meet certain conditions.

    Args:
        imap_server (str): The IMAP server address.
        email_address (str): The email address to log in.
        email_password (str): The email account password.
        mails_db (Any): Database or storage to use for condition checks.
        condition_function (Callable): Function to determine whether an email should be deleted.
    """
    # Connect to the IMAP server using SSL encryption
    with imaplib.IMAP4_SSL(imap_server) as mail:

        # Log in to the email account
        mail.login(email_address, email_password)

        # Select the inbox folder to search in
        mail.select("inbox")

        # Get the current UTC time and calculate the threshold time (10 minutes ago)
        current_time_utc = get_current_utc_time()
        ten_minutes_ago = current_time_utc - timedelta(minutes=10)

        # Format the date string for IMAP search (e.g., "18-Mar-2025")
        since_str = current_time_utc.strftime("%d-%b-%Y")

        # Search for recent email IDs since today
        email_ids = search_recent_emails(mail, since_str)

        if not email_ids:
            print("No recent emails found.")
            return

        # Iterate over the found email IDs
        for email_id in email_ids:
            try:
                # Fetch the email message by its ID
                msg = fetch_email(mail, email_id)

                if not msg:
                    continue

                # Extract the 'From' address and parse the 'Date' header
                from_ = msg.get("From")
                email_date = parse_email_date(msg.get("Date"))

                if not email_date:
                    print(f"Failed to parse date for email ID {email_id}")
                    continue

                # Check if the email is within the last 10 minutes and satisfies the given condition
                if email_date >= ten_minutes_ago and condition_function(
                    from_, mails_db, email_date
                ):
                    # Delete the email if conditions are met
                    delete_email(mail, email_id)
                    print(f"Deleted email: {msg}")
                else:
                    print(f"Email skipped (date or condition): {msg}")

            except Exception as e:
                # Handle any exceptions that occur during processing
                print(f"Error fetching email with ID {email_id}: {e}")

        # Logout is optional because the context manager will close the connection
        mail.logout()
