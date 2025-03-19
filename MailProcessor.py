from abc import ABC, abstractmethod
from datetime import timedelta
import imaplib
import os
import smtplib
import sys
from typing import List

root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(root_dir)

import utils as utils


class MailProcessor(ABC):
    def __init__(
        self,
        project: str,
        _SMTP_SERVER: str,
        _SMTP_PORT: str,
        _EMAIL_ADDRESS: str,
        _EMAIL_PASSWORD: str,
    ):
        self.project = project
        self.SMTP_SERVER = _SMTP_SERVER
        self.SMTP_PORT = _SMTP_PORT
        self.EMAIL_ADDRESS = _EMAIL_ADDRESS
        self.EMAIL_PASSWORD = _EMAIL_PASSWORD

        self.IMAP_SERVER = self.SMTP_SERVER  # FIXME? should IMAP_SERVER be specific?
        self.lang = ""
        self.body = ""
        self.title = ""

    @abstractmethod
    def set_lang_and_subject(self, *args, **kwargs):
        pass

    def send_emails(self, to_emails: List[str]) -> None:
        message = utils.create_multipart_message(
            from_email=self.EMAIL_ADDRESS,
            to_emails=to_emails,
            subject=self.title,
            body=self.body,
            bcc=True,
        )
        self._send_message(message)

    def send_email(self, to_email: str):
        message = utils.create_multipart_message(
            from_email=self.EMAIL_ADDRESS,
            to_emails=[to_email],
            subject=self.title,
            body=self.body,
            bcc=False,
        )
        self._send_message(message)

    def _send_message(self, message):
        with smtplib.SMTP_SSL(self.SMTP_SERVER, self.SMTP_PORT) as server:
            server.login(self.EMAIL_ADDRESS, self.EMAIL_PASSWORD)
            server.send_message(message)
