from datetime import datetime, timedelta
import os
import sys
from typing import List

root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(root_dir)

from utils import get_current_utc_time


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
