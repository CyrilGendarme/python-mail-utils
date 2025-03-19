import os
import sys
from typing import TypedDict


root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(root_dir)

from common_condition_functions import (
    is_recent_and_not_in_list_to_ignore,
)
from MailProcessor import MailProcessor
from utils import check_and_delete_mails, get_current_utc_time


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


# Usage of TypedDict is better to avoid really avoidable errors at runtime
class ConditionArgs(TypedDict):
    known_senders: list[str]
    threshold_time: int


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

    # Stronger typing
    condition_args: ConditionArgs = {
        "known_senders": ["trusted_sender@example.com"],
        "threshold_time": 5,
    }

    check_and_delete_mails(
        imap_server="mail.belgae.be",
        email_address=EMAIL_ADDRESS,
        email_password=EMAIL_PASSWORD,
        box_name="inbox",
        condition_function=is_recent_and_not_in_list_to_ignore,
        condition_function_args=condition_args,
        search_criterion_prefilter=f'SINCE "{get_current_utc_time().strftime("%d-%b-%Y")}"',
    )


if __name__ == "__main__":
    main()
