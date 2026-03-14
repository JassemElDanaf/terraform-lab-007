#!/usr/bin/env python3
"""
Lab 007 Diagnostic Script
Tests ALB, backend, and web tier connectivity
"""

import subprocess
import json
import urllib.request
import urllib.error
import sys
import time

def run_aws_cli(command):
    """Run AWS CLI command and return parsed JSON"""
    try:
        result = subprocess.run(
            f"aws {command} --region us-east-1",
            shell=True,
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            try:
                return json.loads(result.stdout)
            except:
                return result.stdout
        else:
            return f"Error: {result.stderr}"
    except subprocess.TimeoutExpired:
        return "Timeout"
    except Exception as e:
        return f"Exception: {str(e)}"

def test_alb():
    """Test ALB endpoint"""
    alb_url = "http://Lab-ALB-967248652.us-east-1.elb.amazonaws.com"
    print("\n=== ALB Connectivity Test ===")
    print(f"Testing: {alb_url}")
    
    try:
        print("Fetching...", end="", flush=True)
        response = urllib.request.urlopen(alb_url, timeout=15)
        print(f" ✓ Status {response.status}")
        
        content = response.read().decode('utf-8')
        print(f"Content size: {len(content)} bytes")
        
        checks = {
            "Jassem El Danaf": "Jassem El Danaf" in content,
            "Two-Tier App": "Two-Tier App" in content,
            "Backend Health Check": "Backend Health Check" in content,
            "Backend Data": "Backend Data" in content,
        }
        
        for check, found in checks.items():
            print(f"  {'✓' if found else '✗'} {check}")
            
        return True
        
    except urllib.error.HTTPError as e:
        print(f"\n✗ HTTP {e.code}: {e.reason}")
        try:
            body = e.read().decode('utf-8', errors='ignore')
            print(f"Response body (first 300 chars): {body[:300]}")
        except:
            pass
        return False
        
    except urllib.error.URLError as e:
        print(f"\n✗ URL Error: {e.reason}")
        return False
        
    except Exception as e:
        print(f"\n✗ Exception: {type(e).__name__}: {str(e)}")
        return False

def test_web_tier():
    """Get web instance details from AWS"""
    print("\n=== Web Tier Instances ===")
    
    data = run_aws_cli("ec2 describe-instances --filters 'Name=tag:Name,Values=ASG-Web-Server' 'Name=instance-state-name,Values=running' --query 'Reservations[].Instances[].[InstanceId,PrivateIpAddress,PublicIpAddress,State.Name]' --output json")
    
    if isinstance(data, list) and len(data) > 0:
        print(f"Found {len(data)} running web instance(s):")
        for instance in data:
            instance_id, private_ip, public_ip, state = instance
            print(f"  {instance_id}: {private_ip} | Public: {public_ip if public_ip else 'None'} | {state}")
            
        # Test HTTP on first instance
        if data[0][2]:
            print(f"\nTesting HTTP on {data[0][2]}...")
            try:
                response = urllib.request.urlopen(f"http://{data[0][2]}", timeout=5)
                print(f"  ✓ Instance responding (HTTP {response.status})")
            except:
                print(f"  ✗ Instance not responding on HTTP")
        return True
    else:
        print("No running web instances found!")
        return False

def test_backend_tier():
    """Get backend instance details from AWS"""
    print("\n=== Backend Tier Instances ===")
    
    data = run_aws_cli("ec2 describe-instances --filters 'Name=tag:Name,Values=ASG-Backend-Server' 'Name=instance-state-name,Values=running' --query 'Reservations[].Instances[].[InstanceId,PrivateIpAddress,State.Name]' --output json")
    
    if isinstance(data, list) and len(data) > 0:
        print(f"Found {len(data)} running backend instance(s):")
        for instance in data:
            instance_id, private_ip, state = instance
            print(f"  {instance_id}: {private_ip} | {state}")
        return True
    else:
        print("No running backend instances found!")
        return False

def test_target_group():
    """Test ALB target group health"""
    print("\n=== ALB Target Group Health ===")
    
    # Get target group ARN
    tg_data = run_aws_cli("elbv2 describe-target-groups --names Lab-TG --query 'TargetGroups[0]' --output json")
    
    if isinstance(tg_data, dict) and 'TargetGroupArn' in tg_data:
        tg_arn = tg_data['TargetGroupArn']
        print(f"Target Group ARN: {tg_arn}")
        
        # Get target health
        health_data = run_aws_cli(f"elbv2 describe-target-health --target-group-arn {tg_arn} --query 'TargetHealthDescriptions[]' --output json")
        
        if isinstance(health_data, list):
            print(f"Targets: {len(health_data)}")
            for target in health_data:
                target_id = target.get('Target', {}).get('Id', 'unknown')
                state = target.get('TargetHealth', {}).get('State', 'unknown')
                reason = target.get('TargetHealth', {}).get('Reason', '')
                desc = target.get('TargetHealth', {}).get('Description', '')
                print(f"  {target_id}: {state} | {reason} {desc}")
        else:
            print(f"Could not parse target health: {health_data}")
    else:
        print("Could not find target group")

def main():
    print("Lab 007 - Comprehensive Diagnostics")
    print("=" * 50)
    print(f"Start time: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Check AWS CLI
    print("\nChecking AWS CLI...")
    result = subprocess.run("aws --version", shell=True, capture_output=True, text=True)
    if result.returncode == 0:
        print(f"AWS CLI: {result.stdout.strip()}")
    else:
        print("AWS CLI not available - some tests will fail")
    
    # Run all tests
    test_backend_tier()
    test_web_tier()
    test_target_group()
    
    alb_ok = test_alb()
    
    # Summary
    print("\n" + "=" * 50)
    print("Summary:")
    if alb_ok:
        print("✓ ALB is responding - web page is loading!")
    else:
        print("✗ ALB is NOT responding with 502/503")
        print("\nPossible causes:")
        print("    1. Web instances not running or unhealthy")
        print("    2. Nginx not responding on port 80")
        print("    3. Backend instances not responding on port 3000")
        print("    4. Security group issues")
        print("\nNext steps:")
        print("    1. Check web instance IPs and SSH to a running one")
        print("    2. SSH to bastion first: ssh ec2-user@100.52.185.188")  
        print("    3. From bastion, SSH to web: ssh ec2-user@<WEB_IP>")
        print("    4. Check Nginx: curl http://localhost/")
        print("    5. Check backend: curl -I http://172.16.10.116:3000/api/health")

if __name__ == "__main__":
    main()
