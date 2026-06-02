import logging
import smtplib
import os
from email.mime.text import MIMEText
from config.settings import ALERT_EMAIL, SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS, SNS_TOPIC_ARN, AWS_REGION

log = logging.getLogger(__name__)


def send_alert(message: str):
    log.warning(message)
    _try_sns(message)
    _try_email(message)


def _try_sns(message: str):
    if not SNS_TOPIC_ARN:
        return
    try:
        import boto3
        sns = boto3.client("sns", region_name=AWS_REGION)
        sns.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject="[CloudMonitor] Infrastructure Alert",
            Message=message
        )
        log.info("Alert sent via SNS.")
    except Exception as e:
        log.error(f"SNS alert failed: {e}")


def _try_email(message: str):
    if not all([ALERT_EMAIL, SMTP_HOST, SMTP_USER, SMTP_PASS]):
        return
    try:
        msg = MIMEText(message)
        msg["Subject"] = "[CloudMonitor] Infrastructure Alert"
        msg["From"]    = SMTP_USER
        msg["To"]      = ALERT_EMAIL

        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.sendmail(SMTP_USER, [ALERT_EMAIL], msg.as_string())
        log.info(f"Alert emailed to {ALERT_EMAIL}.")
    except Exception as e:
        log.error(f"Email alert failed: {e}")
