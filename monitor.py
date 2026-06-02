import boto3
import json
import logging
import time
from datetime import datetime, timedelta
from config.settings import AWS_REGION, THRESHOLDS, CHECK_INTERVAL_SECONDS
from src.alerts import send_alert
from src.metrics import get_ec2_instances, get_metric

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("logs/monitor.log"),
        logging.StreamHandler()
    ]
)
log = logging.getLogger(__name__)


def check_instance(cw_client, instance_id: str, instance_name: str):
    alerts_fired = []
    now = datetime.utcnow()
    start = now - timedelta(minutes=5)

    checks = [
        ("CPUUtilization",    "AWS/EC2", THRESHOLDS["cpu_percent"],    "CPU"),
        ("mem_used_percent",  "CWAgent",  THRESHOLDS["mem_percent"],   "Memory"),
        ("NetworkIn",         "AWS/EC2",  THRESHOLDS["network_in_mb"] * 1e6, "NetworkIn"),
    ]

    for metric_name, namespace, threshold, label in checks:
        value = get_metric(cw_client, namespace, metric_name, instance_id, start, now)
        if value is None:
            continue

        status = "OK" if value < threshold else "ALERT"
        unit = "%" if "percent" in metric_name.lower() or metric_name == "CPUUtilization" else "bytes"
        log.info(f"[{instance_name}] {label}: {value:.2f}{unit} — {status}")

        if status == "ALERT":
            msg = (
                f"[ALERT] {label} threshold exceeded on {instance_name} ({instance_id})\n"
                f"  Value: {value:.2f}{unit}\n"
                f"  Threshold: {threshold}{unit}\n"
                f"  Time: {now.isoformat()}Z"
            )
            send_alert(msg)
            alerts_fired.append(label)

    return alerts_fired


def run_monitor():
    session = boto3.Session(region_name=AWS_REGION)
    ec2_client = session.client("ec2")
    cw_client  = session.client("cloudwatch")

    log.info("Cloud Infrastructure Monitor started.")
    log.info(f"Region: {AWS_REGION} | Interval: {CHECK_INTERVAL_SECONDS}s")
    log.info(f"Thresholds: {json.dumps(THRESHOLDS, indent=2)}")

    while True:
        instances = get_ec2_instances(ec2_client)

        if not instances:
            log.warning("No running EC2 instances found.")
        else:
            log.info(f"Monitoring {len(instances)} instance(s)...")
            for instance_id, instance_name in instances:
                check_instance(cw_client, instance_id, instance_name)

        log.info(f"Sleeping {CHECK_INTERVAL_SECONDS}s until next check...\n")
        time.sleep(CHECK_INTERVAL_SECONDS)


if __name__ == "__main__":
    run_monitor()
