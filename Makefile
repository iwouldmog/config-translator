PYTHON ?= .venv/bin/python

.PHONY: install run test examples clean

install:
	python3 -m venv .venv
	.venv/bin/pip install -r requirements.txt

run:
	$(PYTHON) src/main.py $(ARGS)

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v

examples:
	for file in examples/*.conf; do \
		echo "== $$file"; $(PYTHON) src/main.py -i "$$file"; done

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
