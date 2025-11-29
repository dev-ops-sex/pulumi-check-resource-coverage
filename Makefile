.PHONY: help install test lint format clean coverage reports

help:
	@echo "Available commands:"
	@echo "  make install   - Install package and dependencies"
	@echo "  make test      - Run test suite"
	@echo "  make lint      - Run linting checks"
	@echo "  make format    - Format code with black and isort"
	@echo "  make clean     - Clean build artifacts"
	@echo "  make coverage  - Run tests with coverage report"
	@echo "  make reports   - Generate sample coverage reports"

install:
	pip install -e .
	pip install -r requirements.txt

test:
	pytest tests/ -v

lint:
	flake8 src/ tests/
	black --check src/ tests/
	isort --check src/ tests/

format:
	black src/ tests/
	isort src/ tests/

clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf htmlcov/
	rm -rf reports/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

coverage:
	pytest tests/ --cov=src --cov-report=html --cov-report=term

reports:
	@echo "Generating sample coverage reports..."
	mkdir -p reports
	@echo "Use: pulumi-coverage analyze --provider aws --output ./reports"
