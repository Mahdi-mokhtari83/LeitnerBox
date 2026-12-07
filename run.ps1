$ErrorActionPreference = "Stop"

# Run from the project directory after installing requirements
# and configuring the PostgreSQL environment variables.
python main.py
exit $LASTEXITCODE
