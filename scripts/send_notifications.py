#!/usr/bin/env python3
"""
Send notifications about coverage changes - Task 9
"""

import json
import argparse
import requests
from pathlib import Path
from typing import Dict, Optional


class NotificationService:
    """Send notifications to various services"""
    
    def __init__(self, config: Dict):
        self.config = config
    
    def send_slack(self, message: str, webhook_url: str) -> None:
        """Send notification to Slack"""
        payload = {
            'text': message,
            'username': 'Pulumi Coverage Bot',
            'icon_emoji': ':bar_chart:'
        }
        
        response = requests.post(webhook_url, json=payload)
        response.raise_for_status()
        print("✅ Slack notification sent")
    
    def send_discord(self, message: str, webhook_url: str) -> None:
        """Send notification to Discord"""
        payload = {
            'content': message,
            'username': 'Pulumi Coverage Bot'
        }
        
        response = requests.post(webhook_url, json=payload)
        response.raise_for_status()
        print("✅ Discord notification sent")
    
    def format_coverage_message(self, report_path: Path) -> str:
        """Format coverage data as message"""
        with open(report_path, 'r') as f:
            data = json.load(f)
        
        lines = ["📊 **Pulumi Coverage Report**\n"]
        
        for provider, metrics in data.get('providers', {}).items():
            coverage = metrics['coverage_percentage']
            emoji = '🟢' if coverage >= 80 else '🟡' if coverage >= 50 else '🔴'
            
            lines.append(
                f"{emoji} **{provider.upper()}**: {coverage:.2f}% "
                f"({metrics['covered_resources']}/{metrics['total_cloud_resources']})"
            )
        
        return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description='Send coverage notifications')
    parser.add_argument(
        '--report',
        '-r',
        type=Path,
        required=True,
        help='Path to coverage report JSON'
    )
    parser.add_argument(
        '--slack-webhook',
        help='Slack webhook URL'
    )
    parser.add_argument(
        '--discord-webhook',
        help='Discord webhook URL'
    )
    
    args = parser.parse_args()
    
    service = NotificationService({})
    message = service.format_coverage_message(args.report)
    
    if args.slack_webhook:
        service.send_slack(message, args.slack_webhook)
    
    if args.discord_webhook:
        service.send_discord(message, args.discord_webhook)


if __name__ == '__main__':
    main()
