# Makefile untuk AI Coding Assistant

.PHONY: help install setup train server test clean

help:
	@echo "AI Coding Assistant - Available Commands"
	@echo "========================================"
	@echo "make install       - Install dependencies"
	@echo "make setup         - Setup environment dan create sample data"
	@echo "make verify        - Verify QLoRA configuration"
	@echo "make train         - Start training dengan QLoRA (local)"
	@echo "make train-dist    - Start training dengan QLoRA + distillation"
	@echo "make server        - Start API server"
	@echo "make server-dev    - Start API server (development mode)"
	@echo "make test          - Run tests"
	@echo "make clean         - Clean cache dan temporary files"
	@echo "make format        - Format code dengan black dan isort"
	@echo "make lint          - Run linters"

install:
	pip install -r requirements.txt

setup:
	@echo "Setting up environment..."
	cp .env.example .env
	python3 scripts/create_sample_data.py
	@echo "Setup complete! Edit .env file dengan your API keys."

verify:
	@echo "Verifying QLoRA configuration..."
	python3 scripts/verify_qlora.py

train:
	python scripts/train.py \
		--output_dir=./checkpoints/run1 \
		--use_teacher=False \
		--create_sample_data=True

train-dist:
	python scripts/train.py \
		--output_dir=./checkpoints/run1 \
		--use_teacher=True

server:
	python scripts/run_server.py --host=0.0.0.0 --port=8000

server-dev:
	python scripts/run_server.py --reload=True

test:
	pytest tests/ -v

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf htmlcov

format:
	black src/ scripts/ tests/
	isort src/ scripts/ tests/

lint:
	flake8 src/ scripts/ tests/
	mypy src/ --ignore-missing-imports
