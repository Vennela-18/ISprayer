import time
import RPi.GPIO as GPIO
from firebase import firebase
from services.config_service import ConfigService
from services.global_service import GlobalService
import threading

class WaterStatusService:
    # Firebase connection
    firebase_app = firebase.FirebaseApplication(ConfigService.FIREBASE_URL, None)
    pre_water_level = 0
    
    # # Ensure GPIO mode is set
    # GPIO.setmode(GPIO.BCM)
    # # Set up spray GPIO pin
    # GPIO.setup(ConfigService.WATER_LEVEL_PIN, GPIO.IN)
        
    @staticmethod
    def set_water_level(data):
        """Update water level data in Firebase"""
        try:
            WaterStatusService.firebase_app.put('data', 'water_level', data)
            print(f"Water level updated to {data} in Firebase")
        except Exception as e:
            error_msg = f"Error updating water level in Firebase: {e}"
            # print(error_msg)
            # Log the error
            GlobalService.log_error(
                error_message=error_msg,
                error_source="WaterStatusService.set_water_level",
                error_type="Firebase Update Error",
                exception=e
            )
    
    @staticmethod
    def get_cpu_temperature():
        """Get the CPU temperature from the system"""
        try:
            with open("/sys/class/thermal/thermal_zone0/temp", "r") as file:
                temp_milli_celsius = int(file.read().strip())
                temp_celsius = temp_milli_celsius / 1000.0
                return temp_celsius
        except FileNotFoundError:
            error_msg = "Could not find the temperature file."
            # print(error_msg)
            # Log the error
            GlobalService.log_error(
                error_message=error_msg,
                error_source="WaterStatusService.get_cpu_temperature",
                error_type="File System Error"
            )
            return None
        except Exception as e:
            error_msg = f"An error occurred while reading CPU temperature: {e}"
            # print(error_msg)
            # Log the error
            GlobalService.log_error(
                error_message=error_msg,
                error_source="WaterStatusService.get_cpu_temperature",
                error_type="System Error",
                exception=e
            )
            return None
    
    @staticmethod
    def check_water_level():
        """Continuously monitor water level and update to Firebase when changed"""
        pre_water_level = WaterStatusService.pre_water_level
        while True:
            try:
                # Get CPU temperature
                cpu_temp = WaterStatusService.get_cpu_temperature()
                if cpu_temp is not None:
                    print(f"CPU Temperature: {cpu_temp:.2f} C")
                    
                # Read water level sensor
                pin_data = GPIO.input(ConfigService.WATER_LEVEL_PIN)
                if pin_data != pre_water_level:
                    pre_water_level = pin_data
                    WaterStatusService.pre_water_level = pin_data
                    WaterStatusService.set_water_level(pin_data)
                time.sleep(2)
            except Exception as e:
                error_msg = f"Error in water level monitoring: {e}"
                # print(error_msg)
                # Log the error
                GlobalService.log_error(
                    error_message=error_msg,
                    error_source="WaterStatusService.check_water_level",
                    error_type="Sensor Monitoring Error",
                    exception=e
                )
                # Sleep to prevent tight loop on error
                time.sleep(2)
    
    @staticmethod
    def start_water_level():
        """Start the water level monitoring service"""
        try:
            threading.Thread(target=WaterStatusService.check_water_level).start()
            print("Water level monitoring service started successfully")
        except Exception as e:
            error_msg = f"Failed to start water level monitoring service: {e}"
            # print(error_msg)
            # Log the error
            GlobalService.log_error(
                error_message=error_msg,
                error_source="WaterStatusService.start_water_level",
                error_type="Threading Error",
                exception=e
            )