# ─── Latest Amazon Linux 2023 AMI ───
data "aws_ami" "amazon_linux" {
  most_recent = true
  owners      = ["amazon"]

  filter {
    name   = "name"
    values = ["al2023-ami-*-x86_64"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

# ─── Bastion Host ───
resource "aws_instance" "bastion" {
  ami                    = data.aws_ami.amazon_linux.id
  instance_type          = "t3.micro"
  subnet_id              = aws_subnet.public_1.id
  vpc_security_group_ids = [aws_security_group.bastion.id]
  key_name               = var.key_name

  iam_instance_profile = aws_iam_instance_profile.ec2_ssm.name

  tags = { Name = "Bastion-Host" }
}

# ─── Data source to fetch backend instance IPs ───
data "aws_instances" "backend" {
  filter {
    name   = "tag:Name"
    values = ["ASG-Backend-Server"]
  }

  filter {
    name   = "instance-state-name"
    values = ["running"]
  }

  depends_on = [aws_autoscaling_group.backend]
}

# ─── Data source to fetch web instance IPs ───
data "aws_instances" "web" {
  filter {
    name   = "tag:Name"
    values = ["ASG-Web-Server"]
  }

  filter {
    name   = "instance-state-name"
    values = ["running"]
  }

  depends_on = [aws_autoscaling_group.web]
}