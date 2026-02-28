import time
from firebase import firebase
import threading
import RPi.GPIO as GPIO

from services.config_service import ConfigService
from services.global_service import GlobalService

class CameraControlService:
    # Initialize Firebase
    firebase_app = firebase.FirebaseApplication(ConfigService.FIREBASE_URL, None)
    
    # Camera Control Variables
    current_position = 0
    
    # Set up GPIO for camera control
    # GPIO.setmode(GPIO.BCM)
    # GPIO.setup(ConfigService.STEP_PIN, GPIO.OUT)
    # GPIO.setup(ConfigService.DIR_PIN, GPIO.OUT)
    # GPIO.setup(ConfigService.LIMIT_SWITCH_TOP, GPIO.IN)
    # GPIO.setup(ConfigService.LIMIT_SWITCH_BOTTOM, GPIO.IN)

    @staticmethod
    def rotate_motor_old(steps, delay=(0.0001/3)):
        """Simpler version of rotate motor without limit switch checking."""
        try:
            for _ in range(steps):
                GPIO.output(ConfigService.STEP_PIN, GPIO.HIGH)    
                time.sleep(delay)  # Create a step pulse
                GPIO.output(ConfigService.STEP_PIN, GPIO.LOW)
                time.sleep(delay)  # Create a step pulse
        except Exception as e:
            error_msg = f"Error in rotate_motor_old: {e}"
            # print(error_msg)  # Not needed as GlobalService.log_error already prints to console
            GlobalService.log_error(
                error_message=error_msg,
                error_source="CameraControlService.rotate_motor_old",
                error_type="Motor Control Error",
                exception=e
            )


    @staticmethod
    def rotate_motor_with_limit_check_up(steps, delay=(0.0001/3)):
        """Simpler version of rotate motor without limit switch checking."""
        try:
            GPIO.output(ConfigService.DIR_PIN, GPIO.HIGH)
            for _ in range(steps):
                if str(GPIO.input(ConfigService.LIMIT_SWITCH_TOP)) == "1":
                    GPIO.output(ConfigService.STEP_PIN, GPIO.HIGH)    
                    time.sleep(delay)  # Create a step pulse
                    GPIO.output(ConfigService.STEP_PIN, GPIO.LOW)
                    time.sleep(delay)  # Create a step pulse
                else:
                    print("Hit top limit switch, stopping upward movement")
                    break
        except Exception as e:
            error_msg = f"Error in rotate_motor_with_limit_check_up: {e}"
            # print(error_msg)  # Not needed as GlobalService.log_error already prints to console
            GlobalService.log_error(
                error_message=error_msg,
                error_source="CameraControlService.rotate_motor_with_limit_check_up",
                error_type="Motor Control Error",
                exception=e
            )

    @staticmethod
    def rotate_motor_with_limit_check_down(steps, delay=(0.0001/3)):
        """Simpler version of rotate motor without limit switch checking."""
        try:
            GPIO.output(ConfigService.DIR_PIN, GPIO.LOW)
            for _ in range(steps):
                if str(GPIO.input(ConfigService.LIMIT_SWITCH_BOTTOM)) == "1":
                    GPIO.output(ConfigService.STEP_PIN, GPIO.HIGH)    
                    time.sleep(delay)  # Create a step pulse
                    GPIO.output(ConfigService.STEP_PIN, GPIO.LOW)
                    time.sleep(delay)  # Create a step pulse
                else:
                    print("Hit bottom limit switch, stopping downward movement")
                    break
        except Exception as e:
            error_msg = f"Error in rotate_motor_with_limit_check_down: {e}"
            # print(error_msg)  # Not needed as GlobalService.log_error already prints to console
            GlobalService.log_error(
                error_message=error_msg,
                error_source="CameraControlService.rotate_motor_with_limit_check_down",
                error_type="Motor Control Error",
                exception=e
            )

    @staticmethod
    def set_camera_at_top():
        """Move the camera to the top position."""
        try:
            # CameraControlService.camera_direction = "up"
            GPIO.output(ConfigService.DIR_PIN, GPIO.HIGH)
            print("Moving camera to top position...")
            while True:
                status = GPIO.input(ConfigService.LIMIT_SWITCH_TOP)
                print("top_pin_status :: ", status)
                if str(status) == "1":
                    CameraControlService.rotate_motor_old(1)
                else:
                    print("Camera reached top position")
                    break
        except Exception as e:
            error_msg = f"Error setting camera to top position: {e}"
            # print(error_msg)
            GlobalService.log_error(
                error_message=error_msg,
                error_source="CameraControlService.set_camera_at_top",
                error_type="Camera Positioning Error",
                exception=e
            )

    @staticmethod
    def set_camera_at_bottom():
        """Move the camera to the bottom position."""
        try:
            # CameraControlService.camera_direction = "down"
            GPIO.output(ConfigService.DIR_PIN, GPIO.LOW)
            print("Moving camera to bottom position...")
            while True:
                status = GPIO.input(ConfigService.LIMIT_SWITCH_BOTTOM)
                if str(status) == "0":
                    time.sleep(0.2)  # Wait for the limit switch to stabilize
                    status = GPIO.input(ConfigService.LIMIT_SWITCH_BOTTOM)
                    if str(status) == "0":
                        time.sleep(0.2)  # Wait for the limit switch to stabilize
                        status = GPIO.input(ConfigService.LIMIT_SWITCH_BOTTOM)
                print("bottom_pin_status :: ", status)
                if str(status) == "1":
                    CameraControlService.rotate_motor_old(1)
                else:
                    print("Camera reached bottom position")
                    # Start monitoring for camera control commands
                    threading.Thread(target=CameraControlService.main, daemon=True).start()
                    print("Camera control service started successfully")
                    break
        except Exception as e:
            error_msg = f"Error setting camera to bottom position: {e}"
            # print(error_msg)  # Not needed as GlobalService.log_error already prints to console
            GlobalService.log_error(
                error_message=error_msg,
                error_source="CameraControlService.set_camera_at_bottom",
                error_type="Camera Positioning Error",
                exception=e
            )

    @staticmethod
    def map_value(input_value):
        """Map an input percentage (0-100) to steps (0-total_camera_steps)."""
        try:
            input_min = 0
            input_max = 100
            output_min = 0
            output_max = ConfigService.TOTAL_CAMERA_STEPS
            
            # Ensure the input value is within the input range
            if input_value < input_min:
                input_value = input_min
                print(f"Input value clamped to minimum: {input_min}")
            elif input_value > input_max:
                input_value = input_max
                print(f"Input value clamped to maximum: {input_max}")

            # Map the input value to the output range
            input_range = input_max - input_min
            output_range = output_max - output_min
            mapped_value = ((input_value - input_min) * output_range / input_range) + output_min
            return mapped_value
        except Exception as e:
            error_msg = f"Error mapping value {input_value}: {e}"
            # print(error_msg)  # Not needed as GlobalService.log_error already prints to console
            GlobalService.log_error(
                error_message=error_msg,
                error_source="CameraControlService.map_value",
                error_type="Value Mapping Error",
                exception=e
            )
            # Return a safe default value
            return 0

    @staticmethod
    def main():
        """
        Main function that continuously monitors Firebase for camera position changes
        and adjusts the camera position accordingly.
        """
        while True:
            try:
                data = CameraControlService.firebase_app.get('data', 'camera')
                print("camera_position_percentage :: ", data['camera_position_percentage'])
                
                if (str(data['camera_position_percentage']) != "No plant detected." and 
                    str(data['camera_position_percentage']) != "-1"):
                    
                    # Calculate if we need to move the camera
                    # move_percentage = int(float(data['camera_position_percentage'])) - CameraControlService.current_camera_percentage
                    
                    # if move_percentage > 0:
                    CameraControlService.set_camera((abs(int(float(data['camera_position_percentage'])))))
                    
                # Reset the camera position in Firebase after processing
                # CameraControlService.firebase_app.put('data', 'camera', {"camera_position_percentage":"-1"})
                
                # Small delay to prevent excessive polling
                time.sleep(0.1)
            except KeyError as e:
                error_msg = f"Missing key in Firebase data: {e}"
                # print(error_msg)  # Not needed as GlobalService.log_error already prints to console
                GlobalService.log_error(
                    error_message=error_msg,
                    error_source="CameraControlService.main",
                    error_type="Firebase Data Error",
                    exception=e
                )
                time.sleep(1)  # Wait a bit before retrying
            except ValueError as e:
                error_msg = f"Invalid camera position value: {e}"
                # print(error_msg)  # Not needed as GlobalService.log_error already prints to console
                GlobalService.log_error(
                    error_message=error_msg,
                    error_source="CameraControlService.main",
                    error_type="Value Error",
                    exception=e
                )
                time.sleep(1)  # Wait a bit before retrying
            except Exception as e:
                error_msg = f"Error in camera control main function: {e}"
                # print(error_msg)  # Not needed as GlobalService.log_error already prints to console
                GlobalService.log_error(
                    error_message=error_msg,
                    error_source="CameraControlService.main",
                    error_type="Camera Control Error",
                    exception=e
                )
                time.sleep(1)  # Wait a bit before retrying

    @staticmethod
    def start_service():
        """
        Initialize the camera control system and start the service in a separate thread.
        """
        try:
            # Set camera to initial position
            print("Initializing camera position...")
            CameraControlService.set_camera_at_bottom()
            CameraControlService.current_position = 0
            

        except Exception as e:
            error_msg = f"Failed to start camera control service: {e}"
            # print(error_msg)  # Not needed as GlobalService.log_error already prints to console
            GlobalService.log_error(
                error_message=error_msg,
                error_source="CameraControlService.start_service",
                error_type="Service Initialization Error",
                exception=e
            )
        
    @staticmethod
    def set_camera(percentage):
        """Set camera position to the specified percentage of total travel"""
        try:
            print("-----------Setting camera to percentage:", percentage)
            mapped_value = int(CameraControlService.map_value(percentage))
            print("Mapped value:", mapped_value)
            move_steps = int(mapped_value - CameraControlService.current_position)
            
            if move_steps == 0:
                print("Camera already at requested position")
                return
                
            if move_steps > 0:
                # Move camera up
                print(f"Moving camera up by {move_steps} steps")
                CameraControlService.rotate_motor_with_limit_check_up(move_steps)
            else:
                # Move camera down
                print(f"Moving camera down by {abs(move_steps)} steps")
                CameraControlService.rotate_motor_with_limit_check_down(abs(move_steps))
                
            print("Moving camera by steps:", move_steps)
            CameraControlService.current_position = mapped_value
            print(f"Camera moved to position: {percentage}% (steps: {CameraControlService.current_position})")
        except Exception as e:
            error_msg = f"Error setting camera to {percentage}%: {e}"
            # print(error_msg)  # Not needed as GlobalService.log_error already prints to console
            GlobalService.log_error(
                error_message=error_msg,
                error_source="CameraControlService.set_camera",
                error_type="Camera Positioning Error",
                exception=e
            )