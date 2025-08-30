# FluxClock Science-Grade Makefile

.PHONY: test test-all test-science install clean

# Standard tests
test:
	pytest -q

# Complete science-grade validation
test-science:
	python test_science_grade.py

# Full test suite (unit + science)
test-all: test test-science

# Install in development mode
install:
	pip install -e .

# Run production profiles
production-clock:
	python -m fluxclock.cli profiles/production_clock_timeform.yaml \
		--outbase runs/production_clock --plot --csv \
		--report-slope --code-time-sec 1.0 --H0-km-s-Mpc 70 \
		--report-md runs/production_clock_report.md --report-attach-plots

production-flux:
	python -m fluxclock.cli profiles/production_flux_kform.yaml \
		--outbase runs/production_flux --plot --csv \
		--report-md runs/production_flux_report.md --report-attach-plots

# Clean generated files
clean:
	rm -rf runs/ci/
	rm -rf __pycache__/
	rm -rf fluxclock/__pycache__/
	rm -rf tests/__pycache__/
	rm -rf *.egg-info/
	rm -f *.yaml~
	find . -name "*.pyc" -delete

# Help
help:
	@echo "FluxClock Science-Grade Makefile"
	@echo ""
	@echo "Available targets:"
	@echo "  test          - Run unit tests"
	@echo "  test-science  - Run science-grade validation"
	@echo "  test-all      - Run all tests"
	@echo "  install       - Install in development mode"
	@echo "  production-*  - Run production profiles"
	@echo "  clean         - Clean generated files"
	@echo "  help          - Show this help"