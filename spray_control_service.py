import time
import RPi.GPIO as GPIO
from firebase import firebase
import threading

from services.config_service import ConfigService
from services.global_service import GlobalService

class SprayControlService:
    # Initialize Firebase
    firebase_app = firebase.FirebaseApplication(ConfigService.FIREBASE_URL, None)
    # # Ensure GPIO mode is set
    # GPIO.setmode(GPIO.BCM)
    # # Set up spray GPIO pin
    # GPIO.setup(ConfigService.SPRAY_PIN, GPIO.OUT)
    
    @staticmethod
    def do_spray(timeDelay):
        """Activate spray for the specified time duration in seconds"""
        try:
            GPIO.output(ConfigService.SPRAY_PIN, GPIO.HIGH)
            time.sleep(int(timeDelay))
            GPIO.output(ConfigService.SPRAY_PIN, GPIO.LOW)
            print(f"Spray activated for {timeDelay} seconds")
        except Exception as e:
            error_msg = f"Error in do_spray: {e}"
            # print(error_msg)
            # Log the error
            GlobalService.log_error(
                error_message=error_msg,
                error_source="SprayControlService.do_spray",
                error_type="GPIO Control Error",
                exception=e
            )
    
    @staticmethod
    def get_spray_data():
        """
        Monitor Firebase for severity data and trigger spray based on severity level.
        This method runs in an infinite loop and should be started in a separate thread.
        """
        while True:
            try:
                data = SprayControlService.firebase_app.get('data', 'severity')
                data = data['pesticide']
                # print("pesticide :: ", data)
                
                if str(data) == "10" and ConfigService.is_spray_on and ConfigService.spray_count == 0:
                    ConfigService.spray_count = 1
                    ConfigService.is_spray_on = False
                    SprayControlService.do_spray(2)
                elif str(data) == "15" and ConfigService.is_spray_on and ConfigService.spray_count == 0:
                    ConfigService.spray_count = 1
                    ConfigService.is_spray_on = False
                    SprayControlService.do_spray(4)
                elif str(data) == "25" and ConfigService.is_spray_on and ConfigService.spray_count == 0:
                    ConfigService.spray_count = 1
                    ConfigService.is_spray_on = False
                    SprayControlService.do_spray(6)
                elif str(data) == "35" and ConfigService.is_spray_on and ConfigService.spray_count == 0:
                    ConfigService.spray_count = 1
                    ConfigService.is_spray_on = False
                    SprayControlService.do_spray(8)
            except Exception as e:
                error_msg = f"Error in get_spray_data: {e}"
                # print(error_msg)
                # Log the error
                GlobalService.log_error(
                    error_message=error_msg,
                    error_source="SprayControlService.get_spray_data",
                    error_type="Firebase Data Error",
                    exception=e
                )
                # Sleep to prevent tight loop on error
                time.sleep(1)
    
    @staticmethod
    def start_spray():
        """Start the spray control service in a separate thread"""
        try:
            threading.Thread(target=SprayControlService.get_spray_data).start()
            print("Spray control service started successfully")
        except Exception as e:
            error_msg = f"Failed to start spray control service: {e}"
            # print(error_msg)
            # Log the error
            GlobalService.log_error(
                error_message=error_msg,
                error_source="SprayControlService.start_spray",
                error_type="Threading Error",
                exception=e
            )
        
    @staticmethod
    def set_spray_state(enable=True):
        """
        Enable or disable the spray functionality
        
        Args:
            enable (bool): True to enable spray, False to disable
        """
        try:
            ConfigService.is_spray_on = enable
            if not enable:
                ConfigService.spray_count = 0
                GPIO.output(ConfigService.SPRAY_PIN, GPIO.LOW)
            print(f"Spray state set to {'enabled' if enable else 'disabled'}")
        except Exception as e:
            error_msg = f"Error setting spray state to {enable}: {e}"
            # print(error_msg)
            # Log the error
            GlobalService.log_error(
                error_message=error_msg,
                error_source="SprayControlService.set_spray_state",
                error_type="GPIO Control Error",
                exception=e
            )
    
    @staticmethod
    def reset_spray_count():
        """Reset the spray count to allow spraying again"""
        try:
            ConfigService.spray_count = 0
            print("Spray count reset successfully")
        except Exception as e:
            error_msg = f"Error resetting spray count: {e}"
            # print(error_msg)
            # Log the error
            GlobalService.log_error(
                error_message=error_msg,
                error_source="SprayControlService.reset_spray_count",
                error_type="Configuration Error",
                exception=e
            )