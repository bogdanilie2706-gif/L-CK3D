VENV_PYTHON = venv/bin/python
VENV_PIP = venv/bin/pip


.PHONY: run setup clean

run:
	$(VENV_PYTHON) src/main.py

setup:
	python3 -m venv venv
	$(VENV_PIP) install -r requirements.txt

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +