#!/bin/bash

# Ensure we are in the backend directory
cd "$(dirname "$0")"

# Activate the virtual environment
if [ -d ".venv" ]; then
    echo "Activating virtual environment..."
    source .venv/bin/activate
else
    echo "Error: Virtual environment (.venv) not found. Please run 'python3 -m venv .venv' first."
    exit 1
fi

# Ensure flake8 is installed for style checking
if ! python3 -c "import flake8" &> /dev/null; then
    echo "flake8 not found in virtual environment. Installing flake8..."
    pip install flake8
fi

echo "========================================="
echo "Running PEP 8 Scan on backend codebase..."
echo "========================================="

# Run flake8
# --max-line-length=120: Allows up to 120 characters per line (modern PEP 8 practice)
# --exclude=.venv: Excludes the virtual environment directory
# --statistics: Shows count of each error type
flake8 app/ run.py seed.py --max-line-length=120 --exclude=.venv --statistics

result=$?

echo "========================================="
if [ $result -eq 0 ]; then
    echo "✓ Success! All files are PEP 8 compliant."
else
    echo "✗ Found PEP 8 style issues (see above details)."
    echo ""
    echo "Tip: You can install 'black' or 'autopep8' to automatically format your files:"
    echo "     pip install black"
    echo "     black app/ run.py seed.py"
fi
echo "========================================="

exit $result
