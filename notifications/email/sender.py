import logging
import re
from smtplib import SMTPRecipientsRefused, SMTPResponseException
from time import sleep

from django.conf import settings
from django.core.mail import get_connection, send_mail
from premailer import Premailer

log = logging.getLogger(__name__)


def send_club_email(recipient, subject, html, tags=None):
    log.info(f"Sending email to {recipient}")
    prepared_html = prepare_letter(html, base_url=settings.APP_HOST)
    message = re.sub(r"<[^>]+>", "", prepared_html)
    retry_delays = (1, 2, 4)

    for attempt in range(len(retry_delays) + 1):
        try:
            with get_connection() as connection:
                return send_mail(
                    subject=subject,
                    html_message=prepared_html,
                    message=message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[recipient],
                    connection=connection,
                )
        except (SMTPResponseException, SMTPRecipientsRefused) as error:
            if isinstance(error, SMTPRecipientsRefused):
                codes = tuple(code for code, _ in error.recipients.values())
            else:
                codes = (error.smtp_code,)

            if attempt == len(retry_delays) or not codes or any(code < 400 or code >= 500 for code in codes):
                raise

            delay = retry_delays[attempt]
            log.warning("SMTP returned %s, retrying email in %s seconds", codes, delay)
            sleep(delay)


def prepare_letter(html, base_url):
    html = Premailer(
        html=html,
        base_url=base_url,
        strip_important=False,
        keep_style_tags=True,
        capitalize_float_margin=True,
        cssutils_logging_level=logging.CRITICAL,
    ).transform()
    if "<!doctype" not in html:
        html = f"<!doctype html>{html}"
    return html
