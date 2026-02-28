class ConfigService:
    # Firebase URL for data storage
    FIREBASE_URL = "https://rover-f1983-default-rtdb.firebaseio.com/"
    # Server URL for WebSocket connection
    SERVER_URL = "ws://13.201.107.78:8765"
    
    # GPIO pin numbers for rover control
    FORWARD_PIN = 5 
    BACKWARD_PIN = 6 
    LEFT_PIN = 13 
    RIGHT_PIN = 19 
    SPRAY_PIN = 24
    
    # Class variables for spray control
    is_spray_on = True
    spray_count = 0
    
    # GPIO pin number for water level sensor
    WATER_LEVEL_PIN = 26
    
    # Define GPIO pins for DRV8825
    STEP_PIN = 12   # GPIO Pin for STEP
    DIR_PIN = 16    # GPIO Pin for DIR
    LIMIT_SWITCH_TOP = 27
    LIMIT_SWITCH_BOTTOM = 17
    TOTAL_CAMERA_STEPS = 173770