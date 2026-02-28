# camera control:
import json
import time
from firebase import firebase
import RPi.GPIO as GPIO
import threading


# Initialize Firebase
firebase_app = firebase.FirebaseApplication('https://rover-f1983-default-rtdb.firebaseio.com/', None)

# Define GPIO pins for DRV8825
STEP_PIN = 12   # GPIO Pin for STEP
DIR_PIN = 16    # GPIO Pin for DIR

LIMIT_SWITCH_TOP = 27
LIMIT_SWITCH_BOTTOM = 17 

total_camera_steps = 173770
current_camera_step = 0
current_camera_percentage = 0
camera_direction = "up" # "up" or "down"

GPIO.setmode(GPIO.BCM)

GPIO.setup(STEP_PIN, GPIO.OUT)
GPIO.setup(DIR_PIN, GPIO.OUT)
GPIO.setup(LIMIT_SWITCH_TOP, GPIO.IN)
GPIO.setup(LIMIT_SWITCH_BOTTOM, GPIO.IN)

# Function to rotate the motor
def rotate_motor(steps, delay=(0.0001/3)):
    global camera_direction, current_camera_step, current_camera_percentage
    for _ in range(steps):
        if camera_direction == "up":
            status_top = GPIO.input(LIMIT_SWITCH_TOP)
            status_bottom = GPIO.input(LIMIT_SWITCH_BOTTOM)
            # print("HIGH")
            if  str(status_top) == "1":
                GPIO.output(STEP_PIN, GPIO.HIGH)    
                time.sleep(delay)  # Create a step pulse
                # print("LOW")
                GPIO.output(STEP_PIN, GPIO.LOW)
                time.sleep(delay)  # Create a step pulse
            else:
                # camera at top
                current_camera_step = total_camera_steps
                current_camera_percentage = 100
                break   

        elif camera_direction == "down":
            status_top = GPIO.input(LIMIT_SWITCH_TOP)
            status_bottom = GPIO.input(LIMIT_SWITCH_BOTTOM)
            # print("HIGH")
            if  str(status_bottom) == "1":
                GPIO.output(STEP_PIN, GPIO.HIGH)    
                time.sleep(delay)  # Create a step pulse
                # print("LOW")
                GPIO.output(STEP_PIN, GPIO.LOW)
                time.sleep(delay)  # Create a step pulse
            else:
                # camera at bottom
                current_camera_step = 0
                current_camera_percentage = 0
                break

# Function to rotate the motor
def rotate_motor_old(steps, delay=(0.0001/3)):
    for _ in range(steps):
        GPIO.output(STEP_PIN, GPIO.HIGH)    
        time.sleep(delay)  # Create a step pulse
        # print("LOW")
        GPIO.output(STEP_PIN, GPIO.LOW)
        time.sleep(delay)  # Create a step pulse

def set_camera_at_top():
    global camera_direction
    camera_direction = "up"
    GPIO.output(DIR_PIN, GPIO.HIGH)
    while True:
        status = GPIO.input(LIMIT_SWITCH_TOP)
        print("top_pin_status :: ", status)
        if str(status) == "1":
            rotate_motor(1)
        else:
            break

def set_camera_at_bottom():
    global camera_direction
    camera_direction = "up"
    GPIO.output(DIR_PIN, GPIO.LOW)
    while True:
        status = GPIO.input(LIMIT_SWITCH_BOTTOM)
        print("bottom_pin_status :: ", status)
        if str(status) == "1":
            rotate_motor_old(1)
        else:
            break        

def set_camera_position_in_percentage(percentage):
    global current_camera_percentage, current_camera_step, camera_direction
    LIMIT_SWITCH_PIN = LIMIT_SWITCH_TOP
    map_value_result = int(map_value(percentage))
    print("map_value_result :: ", map_value_result)
    result_steps = int(map_value_result - current_camera_step)
    print("result_steps :: ", result_steps)
    if result_steps > 0:
        # move camera up
        camera_direction = "up"
        GPIO.output(DIR_PIN, GPIO.HIGH)
        LIMIT_SWITCH_PIN = LIMIT_SWITCH_TOP
    else:
        # move camera down
        camera_direction = "down"
        GPIO.output(DIR_PIN, GPIO.LOW)
        LIMIT_SWITCH_PIN = LIMIT_SWITCH_BOTTOM
    current_camera_step = abs(result_steps)
    current_camera_percentage = percentage
    
    for _ in range(abs(result_steps)):
        status = GPIO.input(LIMIT_SWITCH_PIN)
        print("LIMIT_SWITCH_PIN :: ", status)
        if str(status) == "1":
            rotate_motor(1)
        else:
            break    
        # rotate_motor(abs(result_steps))

def map_value(input_value):
    input_min=0
    input_max=100
    output_min=0
    output_max=total_camera_steps
    # Ensure the input value is within the input range
    if input_value < input_min:
        input_value = input_min
    elif input_value > input_max:
        input_value = input_max

    # Map the input value to the output range
    input_range = input_max - input_min
    output_range = output_max - output_min
    mapped_value = ((input_value - input_min) * output_range / input_range) + output_min
    return mapped_value

def main_function():
    while True:
        data = firebase_app.get('data','camera')
        print("camera_position_percentage :: ", data['camera_position_percentage'])
        if str(data['camera_position_percentage']) != "No plant detected.":
            set_camera_position_in_percentage(int(data['camera_position_percentage']))

# threading.Thread(target=move_camera_down).start()
# threading.Thread(target=move_camera_up).start()
set_camera_at_bottom()
main_function()
# print("Camera at bottom")
# set_camera_position_in_percentage(50)
# print("Camera at 50%")
# set_camera_position_in_percentage(30)
# print("Camera at 30%")

