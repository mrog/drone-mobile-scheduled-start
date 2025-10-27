# Cold Car Starter

Automatically starts your car using Drone Mobile when cold weather is detected.

## Features

- Checks the car's temperature.
- Configurable temperature threshold (default: 36°F)
- Secure credential storage using environment variables
- Structured logging for monitoring
- Retry logic for network failures
- Dry-run mode for testing
- Comprehensive error handling
- Runs as cron job on weekdays at 7:15 AM

## Setup

### 1. Install Dependencies
```bash
./setup_env.sh
```

### 2. Configure Location
Edit `config.json` with your settings:
```json
{
  "max_starting_temp": 36,
  "device_key": "optional_device_key_for_multiple_vehicles"
}
```

### 3. Set Up Credentials
Create a `credentials` file in the project directory:
```bash
# Create credentials file
cat > credentials << 'EOF'
# Drone Mobile credentials
DRONE_MOBILE_USERNAME=your_username
DRONE_MOBILE_PASSWORD=your_password
EOF

# Set secure permissions (readable only by owner)
chmod 600 credentials
```

For root-only access, set ownership and permissions:
```bash
sudo chown root:root credentials
sudo chmod 600 credentials
```

### 4. Set Up Cron Job
Add to your crontab (`crontab -e`):
```bash
15 7 * * 1-5 cd /path/to/cold_car_starter && ./run_cold_car_starter.sh >> cold_car_starter.log 2>&1
```

**Note:** Cron jobs don't inherit your shell environment variables. You may need to add the environment variables to the cron job or modify `run_cold_car_starter.sh` to source your shell profile.

## Configuration Options

- `max_starting_temp` - Temperature threshold in Fahrenheit (required)
- `device_key` - Specific vehicle device key (optional, required only if you have multiple vehicles)

## Command Line Options

- `--dry-run` - Check the car's temperature, but don't start the car (test mode)

## Manual Testing
```bash
source venv/bin/activate

# Set credentials for testing (or use credentials file)
export DRONE_MOBILE_USERNAME="your_username"
export DRONE_MOBILE_PASSWORD="your_password"

# Test weather check without starting car
python cold_car_starter.py --dry-run

# Normal operation
python cold_car_starter.py
```

## Logging

The application uses structured logging. Logs include:
- Temperature readings
- Car start attempts
- Error conditions

## Files

- `cold_car_starter.py` - Main script with improved error handling
- `config.json` - Location and temperature configuration
- `credentials` - Drone Mobile credentials (create this file)
- `setup_env.sh` - Environment setup script
- `run_cold_car_starter.sh` - Cron job runner
- `requirements.txt` - Python dependencies
- `.gitignore` - Git ignore file (excludes credentials and logs)

## Error Handling

The application handles various error conditions:
- Invalid configuration (missing/malformed config.json)
- Network failures (with retry logic)
- Missing environment variables for Drone Mobile credentials

## Security

Credentials are stored as environment variables. Ensure your shell profile files have appropriate permissions (readable only by you).

