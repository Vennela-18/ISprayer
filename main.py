import asyncio
import time
from services.camera_control_service import CameraControlService
from services.global_service import GlobalService
from services.rover_control_service import RoverControlService
from services.send_camera_feed_and_switch_service import SendCameraFeedAndSwitchService
from services.spray_control_service import SprayControlService
from services.water_status_service import WaterStatusService

# Testing the CameraControlService
# CameraControlService.set_camera_at_bottom() # Set the camera to the bottom position
# time.sleep(1)  # Wait for 1 second to ensure the camera is at the bottom position
# CameraControlService.set_camera(10)  # Set the camera to the initial position
# time.sleep(1)  # Wait for 1 second to ensure the camera is at the initial position
# CameraControlService.set_camera(20)  # Set the camera to the initial position
# time.sleep(1)  # Wait for 1 second to ensure the camera is at the initial position
# CameraControlService.set_camera(20)  # Set the camera to the initial position
# time.sleep(1)  # Wait for 1 second to ensure the camera is at the initial position
# CameraControlService.set_camera(30)  # Set the camera to the initial position
# time.sleep(1)  # Wait for 1 second to ensure the camera is at the initial position
# CameraControlService.set_camera(20)  # Set the camera to the initial position

# ------------- Main code start from here -----------------

while True:
    # Check for internet connection
    if GlobalService.check_internet_connection():
        print("Internet connection is available.")
        GlobalService.log_error(
            error_message="Internet connection is available.",
            error_source="Main",
            error_type="Connection Check"
        )
        break
    else:
        print("No internet connection. Retrying in 5 seconds...")
        time.sleep(2)  # Wait for 5 seconds before retrying


# Initialize the GPIO pins
GlobalService.initialize_gpio()

# Start the camera control service
CameraControlService.start_service()  

# To start all movement control threads:
RoverControlService.start_movement_controls()

# To start the spray control service:
SprayControlService.start_spray()

# To start the water level indication:
WaterStatusService.start_water_level()

# Put this in the last line of your script to start the camera feed and switch service
asyncio.get_event_loop().run_until_complete(
    SendCameraFeedAndSwitchService.send_frames_with_switching() 
)