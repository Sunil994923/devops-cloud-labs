# Job 04-Documentation  ->  Build Steps -> Execute shell
cd app
python3 -m venv .venv
. .venv/bin/activate
pip install -q -r requirements.txt
mkdir -p docs
python -m pydoc -w app          # writes app.html (API documentation from the docstrings)
mv app.html docs/
ls -l docs
