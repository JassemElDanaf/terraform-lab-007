# Lab 007 - Terraform Two-Tier Architecture

## Overview
Complete Terraform infrastructure deployment for a two-tier application with:
- **Web Tier**: Nginx reverse proxy (public subnets) via ALB
- **Backend Tier**: Node.js Express API (private subnets)
- **Networking**: VPC with 2 public + 2 private subnets across 2 AZs
- **Load Balancing**: External ALB with auto-scaling groups

## Architecture

```
Internet → ALB (Lab-ALB-967248652.us-east-1.elb.amazonaws.com)
         ↓
         Web ASG (2 instances, public subnets)
         ↓ Nginx Reverse Proxy
         Backend ASG (2 instances, private subnets, port 3000)
```

## Infrastructure Details

### VPC & Networking
- **VPC CIDR**: 172.16.0.0/16
- **Public Subnet 1**: 172.16.1.0/24 (us-east-1a)
- **Public Subnet 2**: 172.16.2.0/24 (us-east-1b)
- **Private Subnet 1**: 172.16.10.0/24 (us-east-1a)
- **Private Subnet 2**: 172.16.11.0/24 (us-east-1b)
- **NAT Gateway**: Provides outbound internet for private subnets
- **Internet Gateway**: Provides inbound/outbound for public subnets

### EC2 Instances
- **Bastion Host**: t3.micro in public subnet (SSH access)
- **Web Tier ASG**: 2 instances (desired), 1 min, 4 max
  - Launch template with Nginx + Reverse proxy config
  - Port 80 (HTTP) from ALB
  - Target group health checks every 15 seconds
- **Backend Tier ASG**: 2 instances (desired), 1 min, 3 max
  - Launch template with Node.js 18 + Express
  - Port 3000 (private, only from web tier)
  - Express endpoints: `/api/health`, `/api/data`

### Load Balancing
- **ALB**: Lab-ALB-967248652.us-east-1.elb.amazonaws.com
- **Target Group**: Lab-TG
  - Health check: GET / every 15 seconds
  - Healthy threshold: 2
  - Unhealthy threshold: 3

### Nginx Configuration
- Serves static HTML with application title
- Reverse proxy to backend: `upstream backend { server 172.16.10.116:3000; server 172.16.11.227:3000; }`
- Location `/api/` proxies to backend instances

### Security
- **Bastion SG**: Allows SSH (22) from anywhere
- **ALB SG**: Allows HTTP (80) from anywhere
- **Web SG**: HTTP from ALB, SSH from bastion
- **Backend SG**: Port 3000 from web tier, SSH from bastion

### SSM Parameters
- `/lab/database/password` (SecureString)
- `/lab/database/host` (String)

## Files

```
terraform-lab/
├── main.tf              # Provider and general config
├── variables.tf         # All variable definitions
├── terraform.tfvars     # Variable values (backend IPs)
├── network.tf           # VPC, subnets, routing, NAT, IGW
├── compute.tf           # Bastion host, data sources
├── asg.tf               # Launch templates, auto-scaling groups
├── alb.tf               # Load balancer, target group, listener
├── security.tf          # Security groups
├── secrets.tf           # SSM parameters, IAM role
├── outputs.tf           # Output values
└── userdata/
    ├── web.sh           # Web tier initialization script
    └── backend.sh       # Backend tier initialization script
```

## Deployment

### Prerequisites
```bash
export AWS_REGION=us-east-1
export AWS_ACCESS_KEY_ID=<your-key>
export AWS_SECRET_ACCESS_KEY=<your-secret>
terraform init
```

### Initialize Infrastructure
```bash
terraform plan
terraform apply
```

### Get Outputs
```bash
terraform output
```

### Access Application
```
http://Lab-ALB-967248652.us-east-1.elb.amazonaws.com
```

### SSH to Bastion
```bash
ssh -i lab-key.pem ec2-user@<bastion-public-ip>
```

### SSH to Backend from Bastion
```bash
# From bastion
ssh -i /tmp/lab-key.pem ec2-user@172.16.10.116
curl http://localhost:3000/api/health
```

## Cleanup

```bash
terraform destroy
```

## Authors
- Jassem El Danaf

## Submission Details
- Screenshots: 1-9 as per Lab 007 requirements
- Repository: https://github.com/JassemElDanaf/terraform-lab-007
- Region: us-east-1
- VPC: vpc-0a12b3aa51f39b3ab
