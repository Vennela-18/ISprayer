import time
from firebase import firebase
import RPi.GPIO as GPIO
import threading

from services.config_service import ConfigService
from services.global_service import GlobalService

class RoverControlService:
    # Initialize Firebase
    firebase_app = firebase.FirebaseApplication(ConfigService.FIREBASE_URL, None)
    # GPIO.setmode(GPIO.BCM)
    
    # # Set up GPIO pins
    # GPIO.setup(ConfigService.FORWARD_PIN, GPIO.OUT)
    # GPIO.setup(ConfigService.BACKWARD_PIN, GPIO.OUT)
    # GPIO.setup(ConfigService.LEFT_PIN, GPIO.OUT)
    # GPIO.setup(ConfigService.RIGHT_PIN, GPIO.OUT)
    # GPIO.setup(ConfigService.SPRAY_PIN, GPIO.OUT)
    
    @staticmethod
    def move_forward(data):
        """Control forward movement of the rover"""
        try:
            if str(data) == "0":
                GPIO.output(ConfigService.FORWARD_PIN, GPIO.HIGH)
                GPIO.output(ConfigService.LEFT_PIN, GPIO.HIGH)
                ConfigService.is_spray_on = True
            else:
                GPIO.output(ConfigService.FORWARD_PIN, GPIO.LOW)
                GPIO.output(ConfigService.LEFT_PIN, GPIO.LOW)
                # Spray Pin Off
                GPIO.output(ConfigService.SPRAY_PIN, GPIO.LOW)
                ConfigService.is_spray_on = False
                ConfigService.spray_count = 0
                print("--Moving forward--")
        except Exception as e:
            error_msg = f"Error in move_forward: {e}"
            # print(error_msg)  # Not needed as GlobalService.log_error already prints to console
            # Log the error to file
            GlobalService.log_error(
                error_message=error_msg,
                error_source="RoverControlService.move_forward",
                error_type="GPIO Control Error",
                exception=e
            )
    
    @staticmethod
    def move_backward(data):
        """Control backward movement of the rover"""
        try:
            if str(data) == "0":
                GPIO.output(ConfigService.BACKWARD_PIN, GPIO.HIGH)
                GPIO.output(ConfigService.RIGHT_PIN, GPIO.HIGH)
                ConfigService.is_spray_on = True
            else:
                GPIO.output(ConfigService.BACKWARD_PIN, GPIO.LOW)
                GPIO.output(ConfigService.RIGHT_PIN, GPIO.LOW)
                # Spray Pin Off
                GPIO.output(ConfigService.SPRAY_PIN, GPIO.LOW)
                ConfigService.is_spray_on = False
                ConfigService.spray_count = 0
                print("--Moving backward--")
        except Exception as e:
            error_msg = f"Error in move_backward: {e}"
            # print(error_msg)  # Not needed as GlobalService.log_error already prints to console
            # Log the error to file
            GlobalService.log_error(
                error_message=error_msg,
                error_source="RoverControlService.move_backward",
                error_type="GPIO Control Error",
                exception=e
            )
    
    @staticmethod
    def move_left(data):
        """Control left movement of the rover"""
        try:
            if str(data) == "0":
                GPIO.output(ConfigService.LEFT_PIN, GPIO.HIGH)
                GPIO.output(ConfigService.BACKWARD_PIN, GPIO.HIGH)
                ConfigService.is_spray_on = True
            else:
                GPIO.output(ConfigService.LEFT_PIN, GPIO.LOW)
                GPIO.output(ConfigService.BACKWARD_PIN, GPIO.LOW)
                # Spray Pin Off
                GPIO.output(ConfigService.SPRAY_PIN, GPIO.LOW)
                ConfigService.is_spray_on = False
                ConfigService.spray_count = 0
                print("--Moving left--")
        except Exception as e:
            error_msg = f"Error in move_left: {e}"
            # print(error_msg)  # Not needed as GlobalService.log_error already prints to console
            # Log the error to file
            GlobalService.log_error(
                error_message=error_msg,
                error_source="RoverControlService.move_left",
                error_type="GPIO Control Error",
                exception=e
            )
    
    @staticmethod
    def move_right(data):
        """Control right movement of the rover"""
        try:
            if str(data) == "0":
                GPIO.output(ConfigService.RIGHT_PIN, GPIO.HIGH)
                GPIO.output(ConfigService.FORWARD_PIN, GPIO.HIGH)
                ConfigService.is_spray_on = True
            else:
                GPIO.output(ConfigService.RIGHT_PIN, GPIO.LOW)
                GPIO.output(ConfigService.FORWARD_PIN, GPIO.LOW)
                # Spray Pin Off
                GPIO.output(ConfigService.SPRAY_PIN, GPIO.LOW)
                ConfigService.is_spray_on = False
                ConfigService.spray_count = 0
                print("--Moving right--")
        except Exception as e:
            error_msg = f"Error in move_right: {e}"
            # print(error_msg)  # Not needed as GlobalService.log_error already prints to console
            # Log the error to file
            GlobalService.log_error(
                error_message=error_msg,
                error_source="RoverControlService.move_right",
                error_type="GPIO Control Error",
                exception=e
            )
    
    @staticmethod
    def check_forward():
        """Continuously check Firebase for forward movement commands"""
        while True:
            try:
                data = RoverControlService.firebase_app.get('control','')
                print("check_forward:", data)
                forwardData = data['f']   
                backData = data['b']   
                leftData = data['r']   
                rightData = data['l']   
                if str(backData) == "0" and str(leftData) == "0" and str(rightData) == "0":
                    RoverControlService.move_forward(forwardData)
            except Exception as e:
                error_msg = f"Error in check_forward: {e}"
                # print(error_msg)  # Not needed as GlobalService.log_error already prints to console
                # Log the error to file
                GlobalService.log_error(
                    error_message=error_msg,
                    error_source="RoverControlService.check_forward",
                    error_type="Firebase Control Error",
                    exception=e
                )
                time.sleep(1)  # Prevent tight loop on error
    
    @staticmethod
    def check_backward():
        """Continuously check Firebase for backward movement commands"""
        while True:
            try:
                data = RoverControlService.firebase_app.get('control','')
                print("check_backward:", data)
                forwardData = data['f']   
                backData = data['b']   
                leftData = data['r']   
                rightData = data['l']  
                if str(forwardData) == "0" and str(leftData) == "0" and str(rightData) == "0":
                    RoverControlService.move_backward(backData)
            except Exception as e:
                error_msg = f"Error in check_backward: {e}"
                # print(error_msg)  # Not needed as GlobalService.log_error already prints to console
                # Log the error to file
                GlobalService.log_error(
                    error_message=error_msg,
                    error_source="RoverControlService.check_backward",
                    error_type="Firebase Control Error",
                    exception=e
                )
                time.sleep(1)  # Prevent tight loop on error
    
    @staticmethod
    def check_left():
        """Continuously check Firebase for left movement commands"""
        while True:
            try:
                data = RoverControlService.firebase_app.get('control','')
                print("check_left:", data)
                forwardData = data['f']   
                backData = data['b']   
                leftData = data['r']   
                rightData = data['l']  
                if str(forwardData) == "0" and str(backData) == "0" and str(rightData) == "0":
                    RoverControlService.move_left(leftData)
            except Exception as e:
                error_msg = f"Error in check_left: {e}"
                # print(error_msg)  # Not needed as GlobalService.log_error already prints to console
                # Log the error to file
                GlobalService.log_error(
                    error_message=error_msg,
                    error_source="RoverControlService.check_left",
                    error_type="Firebase Control Error",
                    exception=e
                )
                time.sleep(1)  # Prevent tight loop on error
    
    @staticmethod
    def check_right():
        """Continuously check Firebase for right movement commands"""
        while True:
            try:
                data = RoverControlService.firebase_app.get('control','')
                print("check_right:", data)
                forwardData = data['f']   
                backData = data['b']   
                leftData = data['r']   
                rightData = data['l']  
                if str(forwardData) == "0" and str(leftData) == "0" and str(backData) == "0":
                    RoverControlService.move_right(rightData)
            except Exception as e:
                error_msg = f"Error in check_right: {e}"
                # print(error_msg)  # Not needed as GlobalService.log_error already prints to console
                # Log the error to file
                GlobalService.log_error(
                    error_message=error_msg,
                    error_source="RoverControlService.check_right",
                    error_type="Firebase Control Error",
                    exception=e
                )
                time.sleep(1)  # Prevent tight loop on error
    
    @staticmethod
    def start_movement_controls():
        """Start all movement control threads"""
        try:
            threading.Thread(target=RoverControlService.check_forward).start()
            threading.Thread(target=RoverControlService.check_backward).start()
            threading.Thread(target=RoverControlService.check_left).start()
            threading.Thread(target=RoverControlService.check_right).start()
            print("All rover control threads started successfully")
        except Exception as e:
            error_msg = f"Failed to start movement control threads: {e}"
            # print(error_msg)  # Not needed as GlobalService.log_error already prints to console
            # Log the error to file
            GlobalService.log_error(
                error_message=error_msg,
                error_source="RoverControlService.start_movement_controls",
                error_type="Threading Error",
                exception=e
            )