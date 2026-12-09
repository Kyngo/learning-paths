---
title: "Cost Management"
weight: 15
---

# Cost Management

AWS bills can grow faster than your infrastructure if unmanaged. Cost optimisation is a continuous practice — not a one-time cleanup. This section covers the tools, patterns, and organisational practices for keeping AWS spend under control.

---

## Understanding Your Bill

### AWS Cost Structure

| Dimension | What You Pay For |
|-----------|-----------------|
| Compute | EC2 hours, Lambda invocations, Fargate vCPU/memory-hours |
| Storage | S3 GB-months, EBS GB-months, snapshots |
| Data transfer | Outbound to internet, cross-AZ, cross-region |
| Requests | S3 GET/PUT, API Gateway calls, SQS messages |
| Provisioned capacity | RDS instances (running 24/7), NAT Gateways, OpenSearch Service |

### Common Cost Surprises

| Surprise | Cause | Fix |
|----------|-------|-----|
| NAT Gateway data fees | All private subnet outbound traffic goes through NAT | Use VPC endpoints for AWS services, minimise cross-AZ |
| Idle RDS instances | Dev/staging databases running 24/7 | Stop/start on schedule, or use Aurora Serverless v2 |
| Unattached EBS volumes | Volumes from terminated EC2 instances | Automated cleanup |
| Old snapshots | Years of daily EBS/RDS snapshots | Lifecycle policies |
| Cross-AZ data transfer | $0.01/GB between AZs adds up | Keep chatty services in the same AZ |
| CloudWatch Logs | High log volume without retention | Set retention policies (7/14/30 days) |

---

## AWS Cost Tools

### Cost Explorer

Visualise and analyse spend over time:

- Filter by service, account, tag, region, instance type
- Group by any dimension
- Forecast future spend based on trends
- Identify cost anomalies

### AWS Budgets

Set spending thresholds and get alerts:

```
Budget: $5,000/month for production account
Alert 1: 80% threshold ($4,000) → email team
Alert 2: 100% threshold ($5,000) → email + SNS → Lambda auto-response
Alert 3: Forecast exceeds budget → early warning
```

### Data Exports and Cost and Usage Report 2.0

Use [AWS Data Exports CUR 2.0](https://docs.aws.amazon.com/cur/latest/userguide/creating-cur.html) for detailed billing line items. Deliver the export to S3, register it in the Glue Data Catalog, and query it with Athena. For this example, substitute the name of the CUR 2.0 table and the dates you want to analyse:

```sql
SELECT line_item_product_code, SUM(line_item_unblended_cost) as cost
FROM cur2_data
WHERE line_item_usage_start_date >= TIMESTAMP '2026-11-01 00:00:00'
  AND line_item_usage_start_date < TIMESTAMP '2026-12-01 00:00:00'
GROUP BY line_item_product_code
ORDER BY cost DESC
LIMIT 10;
```

---

## Pricing Models

### Pricing and commitment options

| Model | Commitment | Typical use |
|-------|------------|-------------|
| On-Demand | None | Variable usage and testing |
| Reserved Instances | Eligible product configuration and term, often 1 or 3 years | Predictable usage matching the reservation terms |
| Compute Savings Plans | Hourly usage commitment for 1 or 3 years | Eligible EC2, Fargate, and Lambda usage |
| EC2 Instance Savings Plans | Hourly usage commitment for 1 or 3 years | EC2 within a selected instance family and Region |
| Database Savings Plans | Hourly usage commitment for 1 year | Eligible database and caching usage, including some serverless and provisioned offerings |
| EC2 Spot Instances | Interruptible capacity with no term commitment | Fault-tolerant workers, batch processing, and CI/CD |

Check [AWS Savings Plans eligibility](https://aws.amazon.com/savingsplans/faqs/) and compare actual rates for your services. Savings Plans are pricing discounts. Capacity reservation is a separate requirement that only certain reservation or capacity products address.

---

## Right-Sizing

Match instance sizes to actual utilisation:

```
Current: m5.2xlarge (8 vCPU, 32 GB) — avg CPU 15%, avg memory 20%
Right-sized: m5.large (2 vCPU, 8 GB) — saves ~75%
```

### Tools

- **AWS Compute Optimizer** — analyses CloudWatch metrics, recommends instance types
- **Cost Explorer Right-Sizing Recommendations** — identifies underutilised instances
- **Trusted Advisor** — checks for idle resources, underutilised instances

### Auto-Scaling

Don't run peak capacity 24/7:

```
Baseline: 2 instances (handles normal traffic)
Peak: 10 instances (auto-scales for traffic spikes)
Schedule: scale down to 1 instance at night (non-production)
```

---

## Tagging Strategy

Tags are the foundation of cost allocation:

| Tag | Purpose | Example |
|-----|---------|---------|
| `Environment` | Filter by env | `production`, `staging`, `development` |
| `Team` | Cost allocation to team | `platform`, `frontend`, `data` |
| `Project` | Cost allocation to project | `checkout`, `search`, `ml-pipeline` |
| `CostCenter` | Finance mapping | `CC-1234` |
| `ManagedBy` | Who manages the resource | `terraform`, `manual`, `cdk` |

**Enforce tags with AWS Organizations SCPs or AWS Config rules.** Untagged resources are unaccountable.

---

## FinOps Practices

### The FinOps Loop

```
Inform → Optimise → Operate → Repeat
```

1. **Inform:** Visibility into who spends what (tags, CUR, dashboards)
2. **Optimise:** Right-size, purchase commitments, eliminate waste
3. **Operate:** Continuous governance (budgets, alerts, anomaly detection)

### Quick Wins Checklist

- [ ] Delete unattached EBS volumes and old snapshots
- [ ] Set CloudWatch Logs retention (not "Never expire")
- [ ] Stop dev/staging RDS instances outside business hours
- [ ] Use S3 Intelligent-Tiering for infrequently accessed data
- [ ] Enable S3 Lifecycle rules (move to Glacier after 90 days)
- [ ] Use VPC endpoints instead of NAT Gateway for AWS service traffic
- [ ] Review and terminate unused Elastic IPs, load balancers, NAT gateways
- [ ] Buy Savings Plans for steady-state compute
- [ ] Enable Cost Anomaly Detection in Cost Explorer
- [ ] Tag every resource — enforce via SCP or Config rule

---

## Key Takeaways

- Cost surprises come from NAT Gateway data fees, idle databases, old snapshots, and CloudWatch Logs retention.
- Compare Compute, EC2 Instance, and Database Savings Plans against eligible usage and reservation alternatives before committing.
- Right-sizing is the highest-impact single action — most instances run at 10-20% utilisation.
- Tags are mandatory for cost accountability. Untagged resources are invisible to cost analysis.
- FinOps is a continuous loop: inform, optimise, operate. Set budgets and alerts from day one.
- Use Cost Explorer for analysis, Budgets for alerts, Compute Optimizer for right-sizing, and CUR for deep dives.
