# Job 02-UnitTesting  ->  Build Steps -> Execute shell
cd app
python3 -m venv .venv
. .venv/bin/activate
pip install -q -r requirements-dev.txt
python -m pytest -v --junitxml=reports/junit.xml
