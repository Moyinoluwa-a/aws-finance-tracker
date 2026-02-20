# Personal Finance Tracker - AWS CP Level Project

## Project Overview
A web-based personal finance tracker deployed on AWS demonstrating VPC networking, security architecture, and multi-tier application design at the Cloud Practitioner level.

## Problem Statement
This is a **learning/portfolio project** built to showcase AWS networking and infrastructure design knowledge. The Finance Tracker app itself is simple—users log expenses and view a summary—but the focus is entirely on **how it's deployed securely across AWS infrastructure**.

## Architecture

### VPC & Networking
- **VPC:** finance-tracker-vpc (10.0.0.0/16)
- **Availability Zones:** Spans 3 AZs (us-east-1a, us-east-1b, us-east-1c)

### Subnets (7 total)
**Public Subnets (Edge Layer - Internet facing):**
- public-subnet-1 (10.0.1.0/24, us-east-1a)
- public-subnet-2 (10.0.2.0/24, us-east-1b)
- Contains: ALB, NAT Gateway

**Private Subnets (Application Layer - No direct internet):**
- private-subnet-1 (10.0.10.0/24, us-east-1a)
- private-subnet-2 (10.0.11.0/24, us-east-1b)
- Contains: EC2 instances

**Database Subnets (Data Layer - Completely isolated):**
- db-subnet (us-east-1a)
- db-subnet-2 (us-east-1b)
- db-3 (us-east-1c)
- Contains: RDS Aurora MySQL instances

### Compute
- **EC2:** 2 x t3.micro instances in private subnets
- **Runtime:** Python Flask application on port 5000
- **IAM Role:** EC2-SSM-Role (AmazonSSMManagedInstanceCore policy for Systems Manager access)

### Load Balancing
- **ALB:** finance-tracker-alb
- **Protocol:** HTTP (port 80)
- **Target Group:** Routes to EC2 instances on port 5000
- **Health Check:** /health endpoint

### Database
- **Type:** AWS RDS Aurora MySQL Multi-AZ Cluster
- **Instances:** 3 (1 writer + 2 readers for automatic failover)
- **Configuration:** 
  - Writer instance: us-east-1a
  - Reader instance: us-east-1b
  - Reader instance: us-east-1c
- **Endpoint:** finance-tracker-db.cluster-cwfiw4oyy21d.us-east-1.rds.amazonaws.com

### Network Security

**3 Security Groups enforcing least-privilege access:**

1. **ALB Security Group (alb-sg)**
   - Inbound: HTTP port 80 from anywhere (0.0.0.0/0)
   - Outbound: All traffic (default)

2. **EC2 Security Group (ec2-sg)**
   - Inbound: Port 5000 from ALB security group ONLY
   - Inbound: SSH port 22 from your IP (for management)
   - Outbound: All traffic (for package updates via NAT)

3. **RDS Security Group (rds-sg)**
   - Inbound: MySQL port 3306 from EC2 security group ONLY
   - No direct internet access

### Route Tables (4)
- **public-rt:** Routes 0.0.0.0/0 → Internet Gateway
- **private-rt:** Routes 0.0.0.0/0 → NAT Gateway
- **db-rt:** No internet route (isolated)
- **Default:** AWS managed

### Network Access
- **Internet Gateway:** finance-tracker-igw
- **NAT Gateway:** my-nat-1 (in public-subnet-1)
- Allows private EC2 to download updates securely without direct internet exposure

## Network Design Principles Demonstrated

### 1. Defense in Depth
- Public subnets only have ALB and NAT Gateway (no application servers)
- Private subnets have application servers (only accessible through ALB)
- Database subnet is completely isolated (only EC2 can connect)

### 2. Least Privilege Access
- ALB accepts public traffic (HTTP port 80)
- EC2 only accepts from ALB (port 5000)
- RDS only accepts from EC2 (port 3306)
- Each layer only talks to the layer it needs

### 3. High Availability
- 2 EC2 instances across 2 AZs
- Aurora cluster with 3 instances across 3 AZs (1 writer + 2 readers)
- Automatic failover if primary goes down
- ALB distributes traffic across instances

### 4. Secure Outbound Access
- Private subnets use NAT Gateway for updates
- EC2 instances can reach internet for package downloads
- Requests go: EC2 → NAT Gateway → IGW → Internet
- Return traffic routed back through NAT
- Inbound internet access completely blocked

## Technologies Used
- **AWS Services:** VPC, EC2 (t3.micro), RDS Aurora MySQL Multi-AZ, Application Load Balancer, Security Groups, NAT Gateway, Systems Manager, Internet Gateway
- **Compute:** Python 3.9, Flask web framework
- **Database:** MySQL Community Edition (Aurora)
- **Access:** AWS Systems Manager Session Manager (IAM role-based)

## Key Learnings

### Networking
- VPC subnet design across multiple availability zones
- Security Group ingress/egress rules for traffic control
- Network segmentation (public/private/database layers)
- Route tables and routing logic

### Database
- RDS Aurora Multi-AZ cluster architecture
- Database subnet groups for cluster node placement
- Automatic failover and read replicas

### Application Deployment
- Load balancing and traffic distribution
- Health checks and auto-healing
- Private subnet isolation for application servers
- IAM roles for EC2 instance permissions

### Security
- Least-privilege access patterns
- Network segmentation as security boundary
- Defense in depth with multiple layers
- Secure database isolation

## How to Recreate This Project

### Prerequisites
- AWS Account (free tier eligible)
- AWS Console access
- Basic understanding of networking concepts

### Setup Steps

1. **Create VPC:** 10.0.0.0/16

2. **Create Subnets:**
   - Public: 10.0.1.0/24 (1a), 10.0.2.0/24 (1b)
   - Private: 10.0.10.0/24 (1a), 10.0.11.0/24 (1b)
   - Database: One subnet in each AZ (1a, 1b, 1c)

3. **Create Internet Gateway & attach to VPC**

4. **Create NAT Gateway** in public subnet (allocate Elastic IP)

5. **Create Route Tables:**
   - Public route: 0.0.0.0/0 → IGW
   - Private route: 0.0.0.0/0 → NAT
   - Database route: None (isolated)

6. **Create Security Groups** (ALB, EC2, RDS) with rules shown above

7. **Create RDS Aurora MySQL Multi-AZ Cluster**
   - DB identifier: finance-tracker-db
   - Database name: finance_db
   - Place in database subnet group across 3 AZs

8. **Create IAM Role:**
   - EC2-SSM-Role
   - Attach: AmazonSSMManagedInstanceCore policy

9. **Create ALB:**
   - Public subnets: both
   - Security group: ALB-SG
   - Target group: Port 5000 health check at /health

10. **Launch 2 EC2 instances (t3.micro):**
    - Private subnets (one in each AZ)
    - Security group: EC2-SG
    - IAM role: EC2-SSM-Role
    - User data: Install Python, Flask, deploy app

11. **Deploy Flask Application**
    - Connect via Systems Manager Session Manager
    - Set database environment variables
    - Create database and tables
    - Run Flask app

12. **Register instances with target group**

13. **Test via ALB DNS name**

## What the App Does

**Simple Expense Tracking:**
- Users select category (Food, Transport, Entertainment, Utilities, Other)
- Enter amount in dollars
- Add optional description
- App saves to RDS database
- Displays all expenses with running total
- Page refreshes to show new expense

**Key endpoints:**
- `GET /` - Main page with form and expense list
- `GET /api/expenses` - Returns all expenses as JSON
- `POST /api/expenses` - Creates new expense
- `GET /health` - Health check for ALB

## Cost Management
- **Free Tier Eligible:** Yes
- **Instance Types:** t3.micro (free tier)
- **RDS:** Aurora free tier eligible for first 12 months
- **Data Transfer:** <1GB used
- **Expected Monthly Cost:** $0 (within free tier limits)
- **All resources torn down** after project completion

## Project Status
✅ Architecture designed and documented
✅ Infrastructure deployed and tested
✅ Application running and data persisting
✅ Load balancer distributing traffic
✅ All resources torn down to avoid charges

## Files in This Repository
- `README.md` - This file
- `app.py` - Flask application source code
- `architecture-diagram.png` - VPC architecture visualization
- `/screenshots` - AWS Console screenshots showing:
  - VPC structure
  - Subnets and route tables
  - Security groups
  - EC2 instances
  - RDS database
  - ALB target group health
  - Working application

## Screenshots

### Architecture
[VPC Resource Map]
Shows all 7 subnets, route tables, and network gateways

### Infrastructure
[EC2 Instances]
Both t3.micro instances running in private subnets

[RDS Cluster]
Aurora Multi-AZ cluster with 3 instances across 3 AZs

[ALB Health]
Both EC2 instances showing "Healthy" in target group

### Application
[Working App]
Finance Tracker loaded through ALB, displaying expenses

## Next Steps / Improvements
- Add multi-region failover
- Implement VPC peering with another VPC
- Add VPC Flow Logs for network monitoring
- Use CloudFormation for infrastructure as code
- Add cost optimization monitoring
- Implement encryption at rest and in transit

## Tear Down Instructions
To avoid AWS charges, delete resources in this order:

1. Delete ALB (EC2 → Load Balancers)
2. Terminate EC2 instances (EC2 → Instances)
3. Delete RDS database (RDS → Databases)
4. Delete NAT Gateways (VPC → NAT Gateways)
5. Release Elastic IPs (VPC → Elastic IPs)
6. Delete VPC (VPC → Your VPCs) - cascades to subnets, route tables, SGs

**Expected cost after cleanup:** $0.00
