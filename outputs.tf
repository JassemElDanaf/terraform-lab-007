output "vpc_id" {
  description = "ID of the VPC"
  value       = aws_vpc.main.id
}

output "alb_dns_name" {
  description = "DNS name of the Application Load Balancer"
  value       = aws_lb.web.dns_name
}

output "bastion_public_ip" {
  description = "Public IP of the bastion host"
  value       = aws_instance.bastion.public_ip
}

output "db_password_ssm_path" {
  description = "SSM path for the database password"
  value       = aws_ssm_parameter.db_password.name
}

output "db_host_ssm_path" {
  description = "SSM path for the database host"
  value       = aws_ssm_parameter.db_host.name
}

output "backend_instance_ips" {
  description = "Private IPs of backend instances"
  value       = data.aws_instances.backend.private_ips
}

output "web_instance_ips" {
  description = "Private IPs of web instances"
  value       = data.aws_instances.web.private_ips
}

output "web_instance_public_ips" {
  description = "Public IPs of web instances"
  value       = data.aws_instances.web.public_ips
}