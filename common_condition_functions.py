from datetime import timedelta
import email
import os
import sys
from typing import List

root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(root_dir)

from submodules.python_mail_utils.utils import get_current_utc_time, parse_email_date


def is_recent(msg: email.message.Message, condition_function_args: dict) -> List[bytes]:
    """
    Condition function that handles searching for recent emails and deletes those that meet certain conditions.

    Args:
        mail: The IMAP connection instance.
        condition_function_args: The mails_db and other required arguments for the condition.

    Returns:
        A list of email IDs that satisfy the condition.
    """
    email_date = parse_email_date(msg.get("Date"))
    if not email_date:
        return False

    threshold_time = condition_function_args[
        "threshold_time"
    ]  # Gotta be hardcoded at some point in call

    current_time_utc = get_current_utc_time()
    xxx_minutes_ago = current_time_utc - timedelta(minutes=threshold_time)

    if email_date and email_date >= xxx_minutes_ago:
        return True

    return False


def is_in_emails_list(
    msg: email.message.Message, condition_function_args: dict
) -> List[bytes]:
    """
    Condition function that handles searching for recent emails and deletes those that meet certain conditions.

    Args:
        mail: The IMAP connection instance.
        condition_function_args: The mails_db and other required arguments for the condition.

    Returns:
        A list of email IDs that satisfy the condition.
    """
    from_ = msg.get("From")
    if not from_:
        return False

    emails = condition_function_args[
        "emails"
    ]  # Gotta be hardcoded at some point in call

    if from_ in emails:
        return True

    return False


def is_recent_and_not_in_emails_list(
    msg: email.message.Message, condition_function_args: dict
) -> List[bytes]:
    return is_recent(msg, condition_function_args) and not is_in_emails_list(
        msg, condition_function_args
    )


def is_recent_and_in_emails_list(
    msg: email.message.Message, condition_function_args: dict
) -> List[bytes]:
    return is_recent(msg, condition_function_args) and is_in_emails_list(
        msg, condition_function_args
    )
