.PHONY: setup run test clean

setup:
	python -m venv .venv
	.venv/bin/pip install --upgrade pip
	.venv/bin/pip install -r requirements.txt

run:
	.venv/bin/python main.py --topic "Building scalable REST APIs with NestJS"

test:
	.venv/bin/pytest -m "not slow"

clean:
	rm -rf .venv __pycache__ .pytest_cache *.pyc output_*.md
