PY=python3
VENV=.venv

.PHONY: setup check install

setup:
	$(PY) -m venv $(VENV)
	. $(VENV)/bin/activate && pip install --upgrade pip setuptools wheel && pip install -e ".[dev]"

check:
	bash ./scripts/run_checks.sh

install: setup
