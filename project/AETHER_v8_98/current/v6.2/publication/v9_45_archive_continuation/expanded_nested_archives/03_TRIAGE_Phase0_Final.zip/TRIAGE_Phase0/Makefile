PYTHON ?= python

.PHONY: test check compile runtime install-check verify

test:
	PYTHONPATH=src $(PYTHON) -m pytest -q

check:
	$(PYTHON) scripts/check_phase0.py

runtime:
	$(PYTHON) scripts/check_runtime_lock.py

compile:
	$(PYTHON) -m compileall -q src tests scripts

install-check:
	$(PYTHON) -m pip check

verify: install-check runtime check compile test
