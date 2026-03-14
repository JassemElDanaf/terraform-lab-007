variable "aws_region" {
  description = "AWS region to deploy resources"
  type        = string
  default     = "us-east-1"
}

variable "vpc_cidr" {
  description = "CIDR block for the VPC"
  type        = string
  default     = "172.16.0.0/16"
}

variable "public_subnet_cidr" {
  description = "CIDR block for the first public subnet"
  type        = string
  default     = "172.16.1.0/24"
}

variable "private_subnet_cidr" {
  description = "CIDR block for the first private subnet"
  type        = string
  default     = "172.16.10.0/24"
}

variable "public_subnet_cidr_2" {
  description = "CIDR block for second public subnet (ALB needs 2 AZs)"
  type        = string
  default     = "172.16.2.0/24"
}

variable "private_subnet_cidr_2" {
  description = "CIDR block for the second private subnet"
  type        = string
  default     = "172.16.11.0/24"
}

variable "key_name" {
  description = "Name of the SSH key pair"
  type        = string
}

variable "my_ip" {
  description = "Your public IP for SSH access (e.g., 203.0.113.50/32)"
  type        = string
}

variable "backend_private_ip" {
  description = "Private IP of one backend instance used by the web tier reverse proxy"
  type        = string
}

variable "backend_private_ip_2" {
  description = "Private IP of second backend instance for load balancing"
  type        = string
  default     = "172.16.11.227"
}