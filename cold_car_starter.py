#!/usr/bin/env python3
import os
import sys
import json
import requests
import drone_mobile
import logging
import argparse
from time import sleep
from typing import Dict, Any, Tuple

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def load_config() -> Dict[str, Any]:
    """Load configuration from config.json"""
    config_path = os.path.join(os.path.dirname(__file__), 'config.json')
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        # Validate required fields
        if not isinstance(config.get('max_starting_temp'), (int, float)):
            raise ValueError("max_starting_temp must be a number")
            
        return config
    except FileNotFoundError:
        raise RuntimeError(f"Config file not found: {config_path}")
    except json.JSONDecodeError as e:
        raise RuntimeError(f"Invalid JSON in config file: {e}")
    except PermissionError:
        raise RuntimeError(f"Permission denied reading config file: {config_path}")

def get_credentials() -> Tuple[str, str]:
    """Get Drone Mobile credentials from environment variables"""
    username = os.getenv('DRONE_MOBILE_USERNAME')
    password = os.getenv('DRONE_MOBILE_PASSWORD')
    
    if not username or not password:
        raise ValueError("DRONE_MOBILE_USERNAME and DRONE_MOBILE_PASSWORD environment variables must be set")
    
    return username, password

def get_device_key(config: Dict[str, Any], vehicles: drone_mobile.Vehicle) -> str:
    """Get device key from config or vehicles"""
    if 'device_key' in config:
        return config['device_key']
    
    all_vehicles = vehicles.getAllVehicles()
    if not all_vehicles:
        raise ValueError("No vehicles found in account")
    if len(all_vehicles) > 1:
        raise ValueError(f"Multiple vehicles found ({len(all_vehicles)}). Please specify device_key in config")
    
    device_key = all_vehicles[0].get('device_key')
    if not device_key:
        raise ValueError("No device_key found in vehicle data")
    
    return device_key

def get_car_temperature(config: Dict[str, Any]) -> int:
    """Get the car's temperature using Drone Mobile library"""
    username, password = get_credentials()
    
    try:
        vehicles = drone_mobile.Vehicle(username, password)
        vehicles.auth()
        all_vehicles = vehicles.getAllVehicles()
        device_key = get_device_key(config, vehicles)
        device_status = vehicles.device_status(device_key)
        temp_c = device_status.get("controller").get("current_temperature")
        temp_f = temp_c * 9 / 5 + 32
        return temp_f

    except Exception as e:
        raise RuntimeError(f"Drone Mobile error: {e}")

def start_car(config: Dict[str, Any]) -> None:
    """Start car using Drone Mobile library"""
    username, password = get_credentials()
    
    try:
        vehicles = drone_mobile.Vehicle(username, password)
        vehicles.auth()
        device_key = get_device_key(config, vehicles)
        vehicles.start(device_key)
        
        logging.info("Car started successfully")
        
    except Exception as e:
        raise RuntimeError(f"Drone Mobile error: {e}")

def is_it_cold(config: Dict[str, Any]) -> bool:
    """Decide if it's cold enough to start the car"""
    max_starting_temp = config['max_starting_temp']
    car_temp = get_car_temperature(config)
    logging.info(f"Car temperature: {car_temp}°F")
    return car_temp <= max_starting_temp

def main() -> None:
    parser = argparse.ArgumentParser(description='Cold Car Starter - Automatically start your car when cold')
    parser.add_argument('--dry-run', action='store_true', help='Test mode - check conditions but don\'t start car')
    args = parser.parse_args()
    
    try:
        config = load_config()
        if is_it_cold(config):
            if args.dry_run:
                logging.info("Cold conditions detected - DRY RUN: would start car")
            else:
                logging.info("Cold conditions detected - starting car")
                start_car(config)
        else:
            logging.info("Not cold enough - car not started")
    except ValueError as e:
        logging.error(f"Configuration error: {e}")
        sys.exit(1)
    except RuntimeError as e:
        logging.error(f"Runtime error: {e}")
        sys.exit(1)
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

