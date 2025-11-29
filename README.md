# pulumi-check-resource-coverage

A comprehensive tool to analyze and report on Pulumi provider coverage across major cloud platforms (AWS, Azure, GCP).

## Overview

This tool compares resources available in cloud provider APIs against what Pulumi providers support, generating detailed coverage reports with metrics and visualizations.

## Features

- 🔍 **Multi-Provider Support**: Analyze AWS, Azure, and GCP providers
- 📊 **Detailed Metrics**: Coverage percentages, service-level breakdowns, and gap analysis
- 📝 **Multiple Report Formats**: HTML, Markdown, and JSON outputs
- 🤖 **CI/CD Integration**: GitHub Actions workflows for automated coverage monitoring
- 📈 **Visualizations**: Interactive HTML reports with charts and progress bars
- 🔔 **Notifications**: Slack and Discord integration for coverage alerts

## Installation

### Prerequisites

- Python 3.8 or higher
- Cloud provider credentials (AWS, Azure, or GCP)
- Pulumi CLI installed with provider plugins

### Install from source

```bash
git clone https://github.com/dev-ops-sex/pulumi-check-resource-coverage.git
cd pulumi-check-resource-coverage
pip install -e .
```

### Install dependencies

```bash
pip install -r requirements.txt
```

## Usage

### Command Line Interface

#### Analyze coverage for all providers

```bash
pulumi-coverage analyze --provider all --output ./reports
```

#### Analyze specific provider

```bash
pulumi-coverage analyze --provider aws --format html json
```

#### Check if a specific resource is covered

```bash
pulumi-coverage check "AWS::EC2::Instance" --provider aws
```

#### List all resources in a provider

```bash
pulumi-coverage list-resources --provider aws --service ec2
```

#### Check configuration

```bash
pulumi-coverage config
```

### Configuration

Set environment variables for cloud provider access:

```bash
# AWS
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_REGION=us-east-1

# Azure
export AZURE_SUBSCRIPTION_ID=your_subscription_id
export AZURE_TENANT_ID=your_tenant_id
export AZURE_CLIENT_ID=your_client_id
export AZURE_CLIENT_SECRET=your_client_secret

# GCP
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
export GCP_PROJECT_ID=your_project_id
```

## Project Structure

```
pulumi-check-resource-coverage/
├── src/
│   ├── __init__.py
│   ├── schema_parser.py          # Task 4: Schema parsing
│   ├── coverage_analyzer.py      # Task 6: Coverage analysis
│   ├── report_generator.py       # Task 7: Report generation
│   ├── cli.py                    # Task 8: CLI interface
│   └── providers/
│       ├── base.py
│       ├── aws_client.py         # Task 5: AWS integration
│       ├── azure_client.py       # Task 5: Azure integration
│       └── gcp_client.py         # Task 5: GCP integration
├── templates/
│   └── coverage_report.html      # HTML report template
├── scripts/
│   ├── merge_reports.py          # Task 9: Report merging
│   └── send_notifications.py     # Task 9: Notifications
├── tests/
│   ├── test_schema_parser.py
│   ├── test_coverage_analyzer.py
│   └── test_report_generator.py
├── .github/
│   └── workflows/
│       └── coverage-check.yml    # Task 9: CI/CD workflow
├── TASKS.md                      # Detailed implementation tasks
├── requirements.txt
├── setup.py
└── README.md
```

## Implementation Tasks

This project implements the following tasks with extensive code examples:

- **Task 4**: Resource Schema Parser - Extract and parse Pulumi provider schemas
- **Task 5**: Cloud Provider API Integration - Fetch resources from AWS, Azure, GCP
- **Task 6**: Coverage Analysis Engine - Calculate metrics and identify gaps
- **Task 7**: Report Generation System - Generate HTML, Markdown, and JSON reports
- **Task 8**: CLI Interface - Command-line tool with Click
- **Task 9**: CI/CD Integration - GitHub Actions workflows and automation

See [TASKS.md](TASKS.md) for detailed implementation details, code examples, and usage instructions.

## Development

### Run tests

```bash
pytest tests/ -v
```

### Run with coverage

```bash
pytest tests/ --cov=src --cov-report=html
```

### Code formatting

```bash
black src/ tests/
isort src/ tests/
flake8 src/ tests/
```

### Pre-commit hooks

```bash
pre-commit install
pre-commit run --all-files
```

## CI/CD

The project includes GitHub Actions workflows for:

- Automated coverage analysis on schedule (daily)
- Coverage reports on pull requests
- Badge generation
- GitHub Pages deployment
- Slack/Discord notifications
- Issue creation for low coverage

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes with tests
4. Run the test suite
5. Submit a pull request

## License

MIT License - See LICENSE file for details

## Support

For issues and questions:
- GitHub Issues: https://github.com/dev-ops-sex/pulumi-check-resource-coverage/issues
- Documentation: See TASKS.md for detailed implementation guides

## Acknowledgments

Built for analyzing Pulumi provider coverage across cloud platforms to help identify resource support gaps and improve infrastructure-as-code tooling.
