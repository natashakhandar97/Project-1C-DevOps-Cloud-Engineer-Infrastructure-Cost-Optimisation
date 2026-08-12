# LendFlow FinOps & Cost Optimization Framework

## Overview
This document covers the plan to cut LendFlow's AWS bill from $180k/month down to $120k/month (saving $60k/mo). We need to do this without breaking any compliance rules (PCI DSS, SOC 2, RBI IT Framework, GDPR) or affecting the 500k monthly loan processing.

We're using the standard FinOps approach: Inform, Optimise, Operate. 

---

## 1. Inform (Visibility)
Getting a handle on where the money is actually going.

### 1.1 Tagging & Governance
We need 100% cost allocation. We'll enforce these mandatory tags on all resources:
- `business_unit`: lending, payments, platform
- `product`: personal_loans, merchant_lending
- `environment`: prod, staging, dev
- `cost_centre`: CC-1001, CC-1002
- `team`: lending-backend, data-engineering
- `compliance`: pci, soc2, rbi, gdpr, none

**Enforcement:**
AWS SCPs will block creation of untagged resources. AWS Config will check for drift.

### 1.2 Cost Dashboards
Setting up AWS Cost Explorer and QuickSight for:
- **Daily Spend vs. Budget:** For the finance team.
- **Unit Economics (Cost per Loan):** Total infra cost / loan volume.
- **Waste Tracking:** Finding 24/7 dev/staging envs that should be off at night.

---

## 2. Optimise (Cutting Costs)
Where we actually save the $60k/mo.

### 2.1 Right-Sizing ($15k/mo savings)
Lots of EC2s are running under 20% CPU.
- **Action:** Downsize based on AWS Compute Optimizer.
- **Constraint:** Can't go below RBI IT redundancy minimums. Core DB read replicas stay as is.

### 2.2 Killing Idle Resources ($10k/mo savings)
Dev/Staging shouldn't run on weekends.
- **Action:** Use AWS Instance Scheduler to shut non-prod down 7 PM to 9 AM on weekdays, and all weekend.
- **Action:** Clean up unattached EBS volumes, idle ELBs, and old RDS snapshots.

### 2.3 Reserved Instances / Savings Plans ($20k/mo savings)
We currently have no RIs.
- **Action:** Buy a 1-year Compute Savings Plan covering 70% of steady-state usage.
- **Action:** Get RDS RIs for prod DBs.
- Keep 30% on-demand for traffic spikes.

### 2.4 Storage Tiering ($7k/mo savings)
Too much data sitting in S3 Standard.
- **Action:** Setup S3 Lifecycle Rules. Move loan docs > 90 days to S3 IA, and > 365 days to Glacier.
- **Constraint:** SOC 2 audit logs need to be kept for 12 months. Moving these to Glacier Deep Archive with Object Lock.

### 2.5 Network Data Transfer ($8k/mo savings)
Cross-AZ traffic is costing too much.
- **Action:** Use VPC Gateway Endpoints for S3 and DynamoDB so we stop paying NAT Gateway fees for this traffic.
- **Constraint:** PCI DSS payment traffic isolation must be maintained.

---

## 3. Operate (Keeping it Optimized)
Making sure the costs don't creep back up.

### 3.1 Auto-Scaling
Need better rules for the 12 microservices. Scale out fast, scale in slow.
- **Loan API:** Target tracking at 60% CPU. Min 2, Max 20.
- **Credit Engine:** Step scaling based on queue size. Min 3, Max 15.
- **Payment Gateway:** Request count based scaling.

### 3.2 Alerts
- **Tool:** AWS Cost Anomaly Detection -> Slack/PagerDuty.
- **Alerts:** 
  - Spend > 200% -> PagerDuty (CFO & CTO)
  - Spend > 150% -> Slack (Eng Managers)
  - Minor drift -> Review in weekly sync

### 3.3 Reviews
- **Weekly:** SRE/FinOps check anomalies.
- **Monthly:** Budget vs Actuals review.
- **Quarterly:** Review RI coverage and big architecture changes.

---

## Appendix A: Technical Configurations

### A.1 Tagging Governance Policy (AWS SCP)
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "RequireFinOpsTagsOnResourceCreation",
      "Effect": "Deny",
      "Action": ["ec2:RunInstances", "rds:CreateDBInstance", "s3:CreateBucket", "dynamodb:CreateTable"],
      "Resource": "*",
      "Condition": {
        "Null": {
          "aws:RequestTag/business_unit": "true",
          "aws:RequestTag/environment": "true"
        }
      }
    }
  ]
}
```

### A.2 Auto-Scaling Templates (Terraform)
```hcl
resource "aws_appautoscaling_policy" "loan_app_api_cpu_policy" {
  name               = "loan-app-api-cpu-target-tracking"
  policy_type        = "TargetTrackingScaling"
  resource_id        = aws_appautoscaling_target.loan_app_api_target.resource_id
  scalable_dimension = aws_appautoscaling_target.loan_app_api_target.scalable_dimension
  service_namespace  = aws_appautoscaling_target.loan_app_api_target.service_namespace

  target_tracking_scaling_policy_configuration {
    predefined_metric_specification {
      predefined_metric_type = "ECSServiceAverageCPUUtilization"
    }
    target_value       = 60.0
    scale_in_cooldown  = 900  # Conservative scale-in
    scale_out_cooldown = 60   # Aggressive scale-out
  }
}
```
