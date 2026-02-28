import RPi.GPIO as GPIO
import os
import logging
from datetime import datetime

from services.config_service import ConfigService
import requests


class GlobalService:
    # Initialize logger
    log_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'rover.log')
    print(f"Log file path: {log_file}")
    
    @staticmethod
    def log_error(error_message, error_source=None, error_type=None, exception=None):
        """
        Log errors to a .log file with timestamp and additional context.
        
        Args:
            error_message (str): The main error message to log
            error_source (str, optional): Source of the error (function, class, etc.)
            error_type (str, optional): Type of error (e.g., 'GPIO Error', 'Network Error')
            exception (Exception, optional): The exception object if available
        """
        try:
            # Create logs directory if it doesn't exist
            log_dir = os.path.dirname(GlobalService.log_file)
            if not os.path.exists(log_dir):
                os.makedirs(log_dir)
            
            # Configure logging
            logging.basicConfig(
                filename=GlobalService.log_file,
                level=logging.ERROR,
                format='%(asctime)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            
            # Construct error message with additional context
            detailed_message = error_message
            if error_source:
                detailed_message = f"[{error_source}] {detailed_message}"
            if error_type:
                detailed_message = f"{error_type}: {detailed_message}"
            if exception:
                detailed_message = f"{detailed_message} - Exception: {str(exception)}"
            
            # Log the error
            logging.error(detailed_message)
            
            # Print to console for debugging
            print(f"ERROR LOGGED: {detailed_message}")
            
        except Exception as e:
            # Fallback if logging itself fails
            print(f"Error in logging system: {str(e)}")
            print(f"Original error: {error_message}")
    
    @staticmethod
    def initialize_gpio():
        try:
            # Initialize GPIO
            GPIO.setmode(GPIO.BCM)
            
            # Set up GPIO for camera control
            GPIO.setup(ConfigService.STEP_PIN, GPIO.OUT)
            GPIO.setup(ConfigService.DIR_PIN, GPIO.OUT)
            GPIO.setup(ConfigService.LIMIT_SWITCH_TOP, GPIO.IN)
            GPIO.setup(ConfigService.LIMIT_SWITCH_BOTTOM, GPIO.IN)
        
            # Set up GPIO pins for rover control
            GPIO.setup(ConfigService.FORWARD_PIN, GPIO.OUT)
            GPIO.setup(ConfigService.BACKWARD_PIN, GPIO.OUT)
            GPIO.setup(ConfigService.LEFT_PIN, GPIO.OUT)
            GPIO.setup(ConfigService.RIGHT_PIN, GPIO.OUT)
            GPIO.setup(ConfigService.SPRAY_PIN, GPIO.OUT)
            
            # Set up spray GPIO pin
            GPIO.setup(ConfigService.SPRAY_PIN, GPIO.OUT)

            # Set up spray GPIO pin
            GPIO.setup(ConfigService.WATER_LEVEL_PIN, GPIO.IN)
            
            # print("GPIO initialization successful")  # Not needed as this is purely informational
        except Exception as e:
            GlobalService.log_error(
                error_message="Failed to initialize GPIO pins",
                error_source="initialize_gpio",
                error_type="GPIO Error",
                exception=e
            )
    
    @staticmethod
    def check_internet_connection():
        try:
            response = requests.get("https://www.google.com", timeout=5)
            if response.status_code == 200:
                # print("Internet connection available (HTTP check)")  # Not needed as this is purely informational
                return True
        except requests.RequestException as e:
            # Log the error
            GlobalService.log_error(
                error_message="Failed to connect to internet",
                error_source="check_internet_connection",
                error_type="Network Error",
                exception=e
            )
        
        # print("No internet connection available")  # Not needed as this is purely informational
        return False