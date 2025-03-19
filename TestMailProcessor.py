from datetime import datetime, timedelta
import os
import sys
from typing import List

root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(root_dir)

from MailProcessor import MailProcessor
from utils import get_current_utc_time, check_and_delete_mails


class TestMailProcessor(MailProcessor):
    """
    Concrete implementation of MailProcessor.
    """

    def set_lang_and_subject(self, lang: str, subject_context: str):
        """
        Set the language, title (subject), and body based on input.
        """
        self.lang = lang
        self.title = f"[{lang.upper()}] Newsletter: {subject_context}"
        self.body = f"Hello!\n\nThis is an automated message about {subject_context}.\n\nRegards."


def is_recent_auto_response(
    from_: str, mails_db: List[str], timestamp: datetime
) -> bool:
    """
    Example condition function for `check_and_delete_mails`.

    Returns True if:
      - Email is from an automated sender
      - OR it's older than 7 days
    """
    cutoff_time = get_current_utc_time() - timedelta(days=7)

    if from_ in mails_db:
        print(f"Manual sender detected: {from_}")
        return False

    if timestamp < cutoff_time:
        print(f"Old email detected ({timestamp}), marked for deletion.")
        return True

    print(f"Skipping recent email from {from_}.")
    return False


def main():
    SMTP_SERVER = "mail.belgae.be"
    SMTP_PORT = 465
    EMAIL_ADDRESS = "collab@belgae.be"
    EMAIL_PASSWORD = "your_password"  # DO NOT hardcode passwords in production!

    processor = TestMailProcessor(
        project="TestProject",
        _SMTP_SERVER=SMTP_SERVER,
        _SMTP_PORT=SMTP_PORT,
        _EMAIL_ADDRESS=EMAIL_ADDRESS,
        _EMAIL_PASSWORD=EMAIL_PASSWORD,
    )

    processor.set_lang_and_subject("en", "test from TestMailProcessor")

    test_recipient = "cyrilgendarme@gmail.com"
    processor.send_email(test_recipient)

    test_recipients = ["cyrilgendarme@gmail.com", "cyrilgendarme123@gmail.com"]
    processor.send_emails(test_recipients)

    # Example mails_db list with known non-automated senders to skip deleting
    known_senders = ["trusted_sender@example.com"]
    check_and_delete_mails(
        imap_server="mail.belgae.be",
        email_address=EMAIL_ADDRESS,
        email_password=EMAIL_PASSWORD,
        mails_db=known_senders,
        condition_function=is_recent_auto_response,
    )


if __name__ == "__main__":
    main()
