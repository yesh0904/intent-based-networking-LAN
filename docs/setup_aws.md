# AWS Deployment Guide

## Overview

This guide covers deploying the OSS/BSS prototype to AWS using Terraform. The deployment includes:

- VPC with public and private subnets across 2 AZs
- Amazon RDS for PostgreSQL
- Amazon ECS for container orchestration
- Optional: Amazon MSK for Kafka (can use containerized Kafka for cost savings)
- CloudWatch for logging and monitoring

## Prerequisites

- AWS Account with appropriate permissions
- AWS CLI configured (`aws configure`)
- Terraform >= 1.0 installed
- Docker for building images
- ECR repository access

## Cost Estimate

### Minimal Configuration (Dev/Demo)
- RDS db.t3.micro: ~$15/month
- ECS Fargate (2 vCPU, 4GB): ~$30/month
- Data transfer: ~$5/month
- **Total: ~$50/month**

### Production Configuration
- RDS db.t3.medium (Multi-AZ): ~$120/month
- ECS Fargate (8 vCPU, 16GB): ~$120/month
- Amazon MSK (3 brokers): ~$300/month
- ALB: ~$20/month
- **Total: ~$560/month**

## Quick Start

### Step 1: Configure Variables

Create `terraform.tfvars`:

```hcl
aws_region         = "us-east-1"
environment        = "dev"
db_instance_class  = "db.t3.micro"
db_username        = "ossuser"
db_password        = "CHANGE_ME_SECURE_PASSWORD"
enable_msk         = false
```

### Step 2: Initialize Terraform

```bash
cd infra/aws
terraform init
```

### Step 3: Plan Deployment

```bash
terraform plan
```

Review the resources that will be created.

### Step 4: Apply Configuration

```bash
terraform apply
```

Type `yes` when prompted. Deployment takes 10-15 minutes.

### Step 5: Get Outputs

```bash
terraform output
```

Note the RDS endpoint and ECS cluster name.

## Detailed Setup

### 1. Build and Push Docker Images

```bash
# Login to ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Create repositories
for service in customer catalog order billing onap-integration alarm-manager assurance; do
  aws ecr create-repository --repository-name oss-bss/$service --region us-east-1
done

# Build and push images
for service in customer catalog order billing onap-integration alarm-manager assurance; do
  cd services/$service
  docker build -t oss-bss/$service:latest .
  docker tag oss-bss/$service:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/oss-bss/$service:latest
  docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/oss-bss/$service:latest
  cd ../..
done
```

### 2. Initialize Database

```bash
# Get RDS endpoint from Terraform output
RDS_ENDPOINT=$(terraform output -raw rds_endpoint)

# Connect via bastion or VPN
psql -h $RDS_ENDPOINT -U ossuser -d ossdb -f ../../infra/local/init-db.sql
```

### 3. Deploy ECS Services

Create ECS task definitions and services (see `infra/aws/ecs-services.tf` for examples).

### 4. Configure Secrets

```bash
# Store secrets in AWS Secrets Manager
aws secretsmanager create-secret \
  --name oss-bss/db-password \
  --secret-string "your-secure-password"

aws secretsmanager create-secret \
  --name oss-bss/jwt-secret \
  --secret-string "your-jwt-secret"
```

## Architecture on AWS

```
Internet
    │
    ▼
[Application Load Balancer]
    │
    ├─────────────────────────┐
    ▼                         ▼
[ECS Service]            [ECS Service]
(Public Subnet)          (Public Subnet)
    │                         │
    └─────────┬───────────────┘
              ▼
    [RDS PostgreSQL]
    (Private Subnet)
              │
              ▼
    [Amazon MSK / Kafka]
    (Private Subnet)
```

## Monitoring

### CloudWatch Logs

```bash
# View logs
aws logs tail /ecs/oss-bss --follow
```

### CloudWatch Metrics

- ECS Container Insights enabled
- Custom metrics from Prometheus exporters
- RDS Performance Insights

### Alarms

Create CloudWatch alarms for:
- ECS CPU/Memory utilization
- RDS connections and CPU
- Application errors

## Scaling

### ECS Auto Scaling

```hcl
resource "aws_appautoscaling_target" "ecs_target" {
  max_capacity       = 10
  min_capacity       = 2
  resource_id        = "service/${aws_ecs_cluster.oss_cluster.name}/${aws_ecs_service.order_service.name}"
  scalable_dimension = "ecs:service:DesiredCount"
  service_namespace  = "ecs"
}

resource "aws_appautoscaling_policy" "ecs_policy" {
  name               = "oss-bss-scaling-policy"
  policy_type        = "TargetTrackingScaling"
  resource_id        = aws_appautoscaling_target.ecs_target.resource_id
  scalable_dimension = aws_appautoscaling_target.ecs_target.scalable_dimension
  service_namespace  = aws_appautoscaling_target.ecs_target.service_namespace

  target_tracking_scaling_policy_configuration {
    target_value = 70.0
    predefined_metric_specification {
      predefined_metric_type = "ECSServiceAverageCPUUtilization"
    }
  }
}
```

## Security Best Practices

1. **Network Security**
   - Services in private subnets
   - Security groups with minimal access
   - VPC endpoints for AWS services

2. **Secrets Management**
   - Use AWS Secrets Manager
   - Rotate credentials regularly
   - Never commit secrets to Git

3. **IAM Roles**
   - Least privilege principle
   - Separate roles for each service
   - Enable CloudTrail for auditing

4. **Encryption**
   - RDS encryption at rest
   - TLS for data in transit
   - KMS for key management

## Backup and Disaster Recovery

### RDS Backups

```hcl
resource "aws_db_instance" "postgres" {
  # ... other config ...
  backup_retention_period = 7
  backup_window          = "03:00-04:00"
  maintenance_window     = "mon:04:00-mon:05:00"
}
```

### Disaster Recovery

- Multi-AZ RDS for high availability
- ECS services across multiple AZs
- Regular snapshots and backups
- Documented recovery procedures

## Troubleshooting

### ECS Tasks Not Starting

```bash
# Check task status
aws ecs describe-tasks --cluster oss-bss-cluster --tasks <task-arn>

# Check logs
aws logs tail /ecs/oss-bss/<service-name> --follow
```

### Database Connection Issues

```bash
# Test connectivity from ECS task
aws ecs execute-command \
  --cluster oss-bss-cluster \
  --task <task-id> \
  --container order-service \
  --interactive \
  --command "/bin/sh"

# Inside container
nc -zv <rds-endpoint> 5432
```

### High Costs

- Use Spot instances for non-critical services
- Right-size RDS instances
- Enable auto-scaling to scale down during low usage
- Use containerized Kafka instead of MSK for dev

## Cleanup

### Destroy All Resources

```bash
terraform destroy
```

**Warning**: This will delete all resources including databases. Ensure you have backups!

### Selective Cleanup

```bash
# Remove specific resources
terraform destroy -target=aws_ecs_service.order_service
```

## Next Steps

1. Set up CI/CD pipeline (GitHub Actions, CodePipeline)
2. Configure custom domain and SSL certificate
3. Implement API Gateway for rate limiting
4. Add WAF for security
5. Set up centralized logging (ELK stack)
6. Implement distributed tracing (X-Ray)

## Support

For AWS-specific issues:
- Check CloudWatch Logs
- Review ECS task definitions
- Verify security group rules
- Consult AWS documentation

For application issues:
- Check service logs
- Verify environment variables
- Test database connectivity
- Review Kafka topic configuration
