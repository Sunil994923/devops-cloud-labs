# Job 03-CodeCoverage  ->  Build Steps -> Execute shell
cd app
python3 -m venv .venv
. .venv/bin/activate
pip install -q -r requirements-dev.txt
python -m pytest -q --cov=app --cov-report=term \
  --cov-report=xml:reports/coverage.xml --cov-report=html:reports/htmlcov \
  --cov-fail-under=80
