# Job 01-Validate-and-Lint  ->  Build Steps -> Execute shell
cd app
python3 -m venv .venv
. .venv/bin/activate
pip install -q -r requirements-dev.txt
python -m py_compile app.py                      # syntax check
flake8 --max-line-length 120 --exclude .venv .   # static checks
