# OSIS 1.0.0-draft.1 — local checks (Python 3.12+)
PYTHON ?= python3
PIP ?= pip

.PHONY: setup check fixtures demos index docker-build docker-check

setup:
	@echo "Installing conformance dependencies..."
	$(PIP) install -r conformance/requirements.txt

fixtures:
	@echo "Running conformance fixtures..."
	$(PYTHON) conformance/osis_check.py
	@echo "Running integrity regressions..."
	$(PYTHON) conformance/test_integrity.py
	@echo "Running robustness checks..."
	$(PYTHON) conformance/robustness.py

demos:
	@echo "Running support-refunds demo..."
	bash example/support-refunds/demo.sh
	@echo "Running cross-domain demo..."
	bash example/cross-domain/demo.sh
	@echo "Running collaborative-engineering demo..."
	$(PYTHON) example/collaborative-engineering/demo.py
	@echo "First-steps compose (expect exit 2)..."
	@set +e; $(PYTHON) tools/osis.py compose example/first-steps/snapshot.yaml; test $$? -eq 2

index:
	@echo "Checking Markdown links..."
	$(PYTHON) scripts/check_links.py
	@echo "Checking requirements index freshness..."
	$(PYTHON) scripts/requirements_index.py --check

check: fixtures demos index
	@echo "All checks passed."

docker-build:
	@echo "Building Docker image osis:1.0.0-draft.1..."
	docker build -t osis:1.0.0-draft.1 .

docker-check: docker-build
	@echo "Running checks inside Docker..."
	docker run --rm osis:1.0.0-draft.1
