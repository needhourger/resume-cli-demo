.PHONY: help install test demo clean lint

help:
	@echo "Available commands:"
	@echo "  make install  - Install dependencies using uv in editable mode"
	@echo "  make test     - Run all tests with pytest"
	@echo "  make demo     - Run demo with mock LLM provider"
	@echo "  make lint     - Run ruff code linter"
	@echo "  make clean    - Clean temporary build and cache files"

install:
	uv sync --extra dev

test:
	uv run pytest -v

demo:
	@echo "\n=== 1. Resume Parsing Test ==="
	uv run resume-cli parse examples/sample_resume.pdf
	@echo "\n=== 2. AI Structured Extraction (Mock) ==="
	uv run resume-cli extract examples/sample_resume.pdf --mock
	@echo "\n=== 3. AI JD Matching & Scoring (Mock) ==="
	uv run resume-cli score examples/sample_resume.pdf --jd examples/sample_jd.txt --mock

lint:
	uv run ruff check .

clean:
	rm -rf .pytest_cache .ruff_cache build dist *.egg-info __pycache__
	find . -type d -name "__pycache__" -exec rm -rf {} +
