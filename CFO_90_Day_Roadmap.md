# LendFlow: 90-Day FinOps Roadmap

## Goal
Cut the AWS bill from $180k/mo to $120k/mo (saving $60k/mo) in 90 days. We need to do this without hitting any downtime or messing up our PCI/SOC2 compliance.

---

## Phase 1: Easy Wins & Visibility (Days 1–30)
**Goal:** $15k/mo savings by Day 30.

**Week 1: Cost Tracking & Tagging**
- Setup AWS SCP to block untagged resources (`business_unit`, `product`, `env`, etc.).
- Build QuickSight dashboards to see daily spend and cost-per-loan.
- Setup AWS Config rules to find stuff we forgot to tag.

**Week 2: Killing Idle Stuff**
- Setup AWS Instance Scheduler so Dev/Staging shuts down at night (7 PM to 9 AM) and on weekends.
- *Expected savings:* ~$10k/mo.

**Week 3: Cleaning up the junk**
- Delete unattached EBS volumes, old Elastic IPs, and idle load balancers.
- Delete RDS snapshots older than 30 days.

**Week 4: Storage Rules**
- Add S3 Lifecycle policies. Move loan docs >90 days old to S3 IA.
- *Expected savings:* ~$5k/mo.

---

## Phase 2: Right-Sizing & Optimization (Days 31–60)
**Goal:** $40k/mo savings (Cumulative)

**Week 5: Looking at the data**
- Go through AWS Compute Optimizer recommendations for EC2 and RDS.
- Make sure we don't accidentally downsize anything below the RBI IT Framework minimums.

**Week 6: Shrinking Dev/Staging**
- Downsize all over-provisioned servers in non-prod by at least 1-2 instance sizes.
- Tweak staging auto-scaling to have lower max limits.

**Week 7: Shrinking Prod**
- Downsize over-provisioned prod EC2 instances (do this during off-peak maintenance windows).
- *Expected savings:* ~$15k/mo.

**Week 8: Network Costs**
- Setup VPC Gateway Endpoints for S3 and DynamoDB so we stop paying NAT Gateway fees for internal traffic.
- Check multi-AZ traffic and optimize where we can (without breaking PCI DSS).
- *Expected savings:* ~$10k/mo.

---

## Phase 3: Automation & Long-term Commits (Days 61–90)
**Goal:** $60k/mo savings (Cumulative)

**Week 9: Fixing Auto-Scaling**
- Tweak the scaling rules for all 12 microservices. They should scale out fast when traffic hits, and scale in slowly.
- Setup Step Scaling for the Credit Scoring Engine (SQS-triggered) to better use those GPUs.

**Week 10: Planning RIs / Savings Plans**
- Finalize a 1-year Compute Savings Plan proposal for the CFO.
- Target is 70% coverage of the new lower baseline.

**Week 11: Buying the Commitments**
- Actually buy the 1-year Compute Savings Plan and the RDS Reserved Instances.
- *Expected savings:* ~$20k/mo drop right away.

**Week 12: Handover**
- Hook up AWS Cost Anomaly Detection to Slack and PagerDuty.
- Set up regular FinOps syncs (weekly for eng, monthly for finance).
- **Final Check:** Show the CFO the updated bill proving we hit the $60k/mo savings target.
