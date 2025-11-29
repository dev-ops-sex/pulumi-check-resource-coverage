#!/usr/bin/env python3
"""
Merge multiple coverage reports into a single combined report - Task 9
"""

import json
import argparse
from pathlib import Path
from typing import Dict, List


def merge_reports(input_dir: Path, output_dir: Path) -> None:
    """
    Merge all JSON coverage reports in input directory.
    
    Args:
        input_dir: Directory containing individual provider reports
        output_dir: Directory to write combined report
    """
    combined_data = {
        'providers': {},
        'timestamp': None,
        'version': '1.0'
    }
    
    # Find all coverage.json files
    report_files = list(input_dir.rglob('coverage.json'))
    
    for report_file in report_files:
        try:
            with open(report_file, 'r') as f:
                data = json.load(f)
            
            # Merge provider data
            if 'providers' in data:
                combined_data['providers'].update(data['providers'])
            
            # Use latest timestamp
            if data.get('generated_at'):
                if not combined_data['timestamp'] or \
                   data['generated_at'] > combined_data['timestamp']:
                    combined_data['timestamp'] = data['generated_at']
        
        except Exception as e:
            print(f"Error processing {report_file}: {e}")
            continue
    
    # Write combined report
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / 'combined_coverage.json'
    
    with open(output_file, 'w') as f:
        json.dump(combined_data, f, indent=2)
    
    print(f"✅ Combined report written to {output_file}")
    print(f"   Providers: {', '.join(combined_data['providers'].keys())}")


def main():
    parser = argparse.ArgumentParser(
        description='Merge coverage reports from multiple providers'
    )
    parser.add_argument(
        '--input',
        '-i',
        type=Path,
        required=True,
        help='Input directory containing provider reports'
    )
    parser.add_argument(
        '--output',
        '-o',
        type=Path,
        required=True,
        help='Output directory for combined report'
    )
    
    args = parser.parse_args()
    merge_reports(args.input, args.output)


if __name__ == '__main__':
    main()
