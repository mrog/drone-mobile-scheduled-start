#!/bin/bash
# Cron runner script for cold car starter

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Read credentials from file and export as environment variables
if [ -f "credentials" ]; then
    while IFS='=' read -r key value; do
        # Skip empty lines and comments
        [[ -z "$key" || "$key" =~ ^[[:space:]]*# ]] && continue
        # Remove quotes from value if present
        value=$(echo "$value" | sed 's/^"\(.*\)"$/\1/' | sed "s/^'\(.*\)'$/\1/")
        export "$key=$value"
    done < credentials
else
    echo "Error: credentials file not found" >&2
    exit 1
fi

# Activate virtual environment and run script
source venv/bin/activate
python cold_car_starter.py "$@"
