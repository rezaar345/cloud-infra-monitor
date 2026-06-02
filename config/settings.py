import os
from dotenv import load_dotenv

load_dotenv()

AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

THRESHOLDS = {
    "cpu_percent":   float(os.getenv("THRESHOLD_CPU",     "80")),
    "mem_percent":   float(os.getenv("THRESHOLD_MEM",     "85")),
    "network_in_mb": float(os.getenv("THRESHOLD_NET_MB",  "500")),
}

CHECK_INTERVAL_SECONDS = int(os.getenv("CHECK_INTERVAL", "300"))

ALERT_EMAIL   = os.getenv("ALERT_EMAIL", "")
SMTP_HOST     = os.getenv("SMTP_HOST",   "smtp.gmail.com")
SMTP_PORT     = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER     = os.getenv("SMTP_USER",   "")
SMTP_PASS     = os.getenv("SMTP_PASS",   "")
SNS_TOPIC_ARN = os.getenv("SNS_TOPIC_ARN", "")
