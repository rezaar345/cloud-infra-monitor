import boto3
import logging
from datetime import datetime
from typing import Optional, List, Tuple

log = logging.getLogger(__name__)


def get_ec2_instances(ec2_client) -> List[Tuple[str, str]]:
    instances = []
    try:
        response = ec2_client.describe_instances(
            Filters=[{"Name": "instance-state-name", "Values": ["running"]}]
        )
        for reservation in response["Reservations"]:
            for inst in reservation["Instances"]:
                instance_id = inst["InstanceId"]
                name = next(
                    (tag["Value"] for tag in inst.get("Tags", []) if tag["Key"] == "Name"),
                    instance_id
                )
                instances.append((instance_id, name))
    except Exception as e:
        log.error(f"Failed to fetch EC2 instances: {e}")
    return instances


def get_metric(
    cw_client,
    namespace: str,
    metric_name: str,
    instance_id: str,
    start_time: datetime,
    end_time: datetime,
    period: int = 300,
    stat: str = "Average"
) -> Optional[float]:
    try:
        response = cw_client.get_metric_statistics(
            Namespace=namespace,
            MetricName=metric_name,
            Dimensions=[{"Name": "InstanceId", "Value": instance_id}],
            StartTime=start_time,
            EndTime=end_time,
            Period=period,
            Statistics=[stat]
        )
        datapoints = response.get("Datapoints", [])
        if not datapoints:
            return None
        return sorted(datapoints, key=lambda x: x["Timestamp"])[-1][stat]
    except Exception as e:
        log.warning(f"Could not fetch {metric_name} for {instance_id}: {e}")
        return None


def get_all_metrics_summary(cw_client, instance_id: str, start_time: datetime, end_time: datetime) -> dict:
    return {
        "cpu":        get_metric(cw_client, "AWS/EC2",  "CPUUtilization",   instance_id, start_time, end_time),
        "memory":     get_metric(cw_client, "CWAgent",  "mem_used_percent", instance_id, start_time, end_time),
        "network_in": get_metric(cw_client, "AWS/EC2",  "NetworkIn",        instance_id, start_time, end_time),
        "network_out":get_metric(cw_client, "AWS/EC2",  "NetworkOut",       instance_id, start_time, end_time),
        "disk_read":  get_metric(cw_client, "AWS/EC2",  "DiskReadBytes",    instance_id, start_time, end_time),
        "disk_write": get_metric(cw_client, "AWS/EC2",  "DiskWriteBytes",   instance_id, start_time, end_time),
    }
