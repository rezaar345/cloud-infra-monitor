# Cloud Infrastructure Monitor

Automated AWS server health tracking and alerting using Python, Boto3, and CloudWatch. Monitors CPU, memory, and network metrics across all running EC2 instances and fires alerts when thresholds are exceeded — via SNS or email.

## Features

- Polls all running EC2 instances in a region every N seconds
- Tracks CPU utilization, memory usage (via CloudWatch Agent), and network I/O
- Configurable thresholds via environment variables
- Dual alert routing: AWS SNS and/or SMTP email
- Structured logging to file and stdout

## Project Structure

```
cloud-infra-monitor/
├── monitor.py          # Main polling loop
├── src/
│   ├── metrics.py      # EC2 instance discovery + CloudWatch metric fetching
│   └── alerts.py       # SNS and email alert routing
├── config/
│   └── settings.py     # Env-based configuration
├── logs/               # Log output directory
├── .env.example        # Environment variable template
├── requirements.txt
└── README.md
```

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your AWS region, thresholds, and alert config
```

## AWS Requirements

- IAM role or credentials with: `cloudwatch:GetMetricStatistics`, `ec2:DescribeInstances`, `sns:Publish`
- CloudWatch Agent installed on instances for memory metrics

## Run

```bash
python monitor.py
```

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `AWS_REGION` | `us-east-1` | AWS region to monitor |
| `THRESHOLD_CPU` | `80` | CPU % alert threshold |
| `THRESHOLD_MEM` | `85` | Memory % alert threshold |
| `THRESHOLD_NET_MB` | `500` | NetworkIn MB alert threshold |
| `CHECK_INTERVAL` | `300` | Seconds between checks |
| `SNS_TOPIC_ARN` | — | SNS topic for alert routing |
| `ALERT_EMAIL` | — | Email address for alerts |

## Tech Stack

- Python 3.10+
- AWS Boto3
- AWS CloudWatch
- AWS SNS
