# ─── Application Load Balancer ───
resource "aws_lb" "web" {
  name               = "Lab-ALB"
  internal           = false
  load_balancer_type = "application"

  security_groups = [aws_security_group.alb.id]
  subnets         = [aws_subnet.public_1.id, aws_subnet.public_2.id]

  tags = { Name = "Lab-ALB" }
}

# ─── Target Group ───
resource "aws_lb_target_group" "web" {
  name     = "Lab-TG"
  port     = 80
  protocol = "HTTP"
  vpc_id   = aws_vpc.main.id

  health_check {
    path                = "/"
    protocol            = "HTTP"
    healthy_threshold   = 2
    unhealthy_threshold = 3
    timeout             = 10
    interval            = 15
  }

  tags = { Name = "Lab-TG" }
}

# ─── Listener ───
resource "aws_lb_listener" "web" {
  load_balancer_arn = aws_lb.web.arn
  port              = 80
  protocol          = "HTTP"

  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.web.arn
  }
}