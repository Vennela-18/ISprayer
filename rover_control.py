# rover control:
import time
from firebase import firebase
import RPi.GPIO as GPIO
import threading

import cv2
import base64
import asyncio
import websockets
import json

# Initialize Firebase
firebase_app = firebase.FirebaseApplication('https://rover-f1983-default-rtdb.firebaseio.com/', None)

pre_water_level = 0
is_spray_on = True
spray_count = 0

GPIO.setmode(GPIO.BCM)

# forward - 5,13
# reverse - 6,19
# left - 6,13
# right - 5,19

# WebSocket server URL
# SERVER_URL = "ws://13.201.107.78:8765"
SERVER_URL = "ws://13.201.107.78:8765"
cameraIndexF = 0
cameraIndexS = 2
count = 0


# Define the GPIO pins
FORWARD_PIN = 5 
BACKWARD_PIN = 6 
LEFT_PIN = 13 
RIGHT_PIN = 19 
SPRAY_PIN = 24
WATER_LEVEL_PIN = 26

# Define GPIO pins for DRV8825
STEP_PIN = 12   # GPIO Pin for STEP
DIR_PIN = 16    # GPIO Pin for DIR
LIMIT_SWITCH_TOP = 27
LIMIT_SWITCH_BOTTOM = 17 

# Camera Control Variable
total_camera_steps = 173770
current_camera_step = 0
current_camera_percentage = 0
camera_direction = "up" # "up" or "down"

# Set up GPIO pins
GPIO.setup(FORWARD_PIN, GPIO.OUT)
GPIO.setup(BACKWARD_PIN, GPIO.OUT)
GPIO.setup(LEFT_PIN, GPIO.OUT)
GPIO.setup(RIGHT_PIN, GPIO.OUT)
GPIO.setup(SPRAY_PIN, GPIO.OUT)
GPIO.setup(WATER_LEVEL_PIN, GPIO.IN)
# 
GPIO.setup(STEP_PIN, GPIO.OUT)
GPIO.setup(DIR_PIN, GPIO.OUT)
GPIO.setup(LIMIT_SWITCH_TOP, GPIO.IN)
GPIO.setup(LIMIT_SWITCH_BOTTOM, GPIO.IN)
                
def move_forward(data):
    global is_spray_on, spray_count
    if str(data) == "0":
        GPIO.output(FORWARD_PIN, GPIO.HIGH)
        GPIO.output(LEFT_PIN, GPIO.HIGH)
        is_spray_on = True
    else:
        GPIO.output(FORWARD_PIN, GPIO.LOW)
        GPIO.output(LEFT_PIN, GPIO.LOW)
        # Spray Pin Off
        GPIO.output(SPRAY_PIN, GPIO.LOW)
        is_spray_on = False
        spray_count = 0
    #print("move_forward")

def move_backward(data):
    global is_spray_on, spray_count
    if str(data) == "0":
        GPIO.output(BACKWARD_PIN, GPIO.HIGH)
        GPIO.output(RIGHT_PIN, GPIO.HIGH)
        is_spray_on = True
    else:
        GPIO.output(BACKWARD_PIN, GPIO.LOW)
        GPIO.output(RIGHT_PIN, GPIO.LOW)
        # Spray Pin Off
        GPIO.output(SPRAY_PIN, GPIO.LOW)
        is_spray_on = False
        spray_count = 0
    #print("move_backward")

def move_left(data):
    global is_spray_on, spray_count
    if str(data) == "0":
        GPIO.output(LEFT_PIN, GPIO.HIGH)
        GPIO.output(BACKWARD_PIN, GPIO.HIGH)
        is_spray_on = True
    else:
        GPIO.output(LEFT_PIN, GPIO.LOW)
        GPIO.output(BACKWARD_PIN, GPIO.LOW)
        # Spray Pin Off
        GPIO.output(SPRAY_PIN, GPIO.LOW)
        is_spray_on = False
        spray_count = 0
    #print("move_left")

def move_right(data):
    global is_spray_on, spray_count
    if str(data) == "0":
        GPIO.output(RIGHT_PIN, GPIO.HIGH)
        GPIO.output(FORWARD_PIN, GPIO.HIGH)
        is_spray_on = True
    else:
        GPIO.output(RIGHT_PIN, GPIO.LOW)
        GPIO.output(FORWARD_PIN, GPIO.LOW)
        # Spray Pin Off
        GPIO.output(SPRAY_PIN, GPIO.LOW)
        is_spray_on = False
        spray_count = 0
    #print("move_right")      

def do_spray(timeDelay):
    # print("do_spray")
    GPIO.output(SPRAY_PIN, GPIO.HIGH)
    time.sleep(int(timeDelay))
    GPIO.output(SPRAY_PIN, GPIO.LOW)      

def check_forward():
    while True:     
        data = firebase_app.get('control','')
        forwardData = data['f']   
        backData = data['b']   
        leftData = data['r']   
        rightData = data['l']   
        if str(backData) == "0" and str(leftData) == "0" and str(rightData) == "0":
            move_forward(forwardData)

def check_backward():
    while True:        
        data = firebase_app.get('control','')
        forwardData = data['f']   
        backData = data['b']   
        leftData = data['r']   
        rightData = data['l']  
        if str(forwardData) == "0" and str(leftData) == "0" and str(rightData) == "0":
            move_backward(backData)


def check_left():
    while True:
        data = firebase_app.get('control','')
        forwardData = data['f']   
        backData = data['b']   
        leftData = data['r']   
        rightData = data['l']  
        if str(forwardData) == "0" and str(backData) == "0" and str(rightData) == "0":
            move_left(leftData)


def check_right():
    while True:
        data = firebase_app.get('control','')
        forwardData = data['f']   
        backData = data['b']   
        leftData = data['r']   
        rightData = data['l']  
        if str(forwardData) == "0" and str(leftData) == "0" and str(backData) == "0":
            move_right(rightData)                                             

def get_spray_data():
    global is_spray_on, spray_count
    while True:
        data = firebase_app.get('data','severity')
        data = data['pesticide']
        # print("pesticide :: ", data)
        if str(data)  == "10" and is_spray_on and spray_count == 0:
            spray_count = 1
            is_spray_on = False
            do_spray(2)
        elif str(data) == "15" and is_spray_on and spray_count == 0:
            spray_count = 1
            is_spray_on = False
            do_spray(4)
        elif str(data) == "25" and is_spray_on and spray_count == 0:
            spray_count = 1
            is_spray_on = False
            do_spray(6)
        elif str(data) == "35" and is_spray_on and spray_count == 0:
            spray_count = 1
            is_spray_on = False
            do_spray(8)

def set_water_level(data):
    firebase_app.put('data', 'water_level', data)

def check_water_level():
    while True:
        global pre_water_level
        cpu_temp = get_cpu_temperature()
        if cpu_temp is not None:
            print(f"CPU Temperature: {cpu_temp:.2f} C")
        pin_data = GPIO.input(WATER_LEVEL_PIN)
        if pin_data != pre_water_level:
            pre_water_level = pin_data
            set_water_level(pin_data)
        time.sleep(2)   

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
            set_camera_position_in_percentage(int(float(data['camera_position_percentage'])))

def set_camera(source):
    vid = cv2.VideoCapture(source)
    if not vid.isOpened():
        raise IOError("Cannot open webcam")
    return vid    

async def send_frames():
    async with websockets.connect(SERVER_URL) as websocket:
        frame_count = 0
        camera_one = set_camera(cameraIndexF)
        camera_one.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        camera_one.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        showFCam = True
        showFrame = True
        while True:
            print("Frame Count: ", frame_count)
            time.sleep(0.5)
            try:
                # Capture frame-by-frame
                # retF, frameF = capF.read()
                # retS, frameS = capS.read()
                if showFCam:
                    ret1, frame1 = camera_one.read()
                    if not ret1:
                        print("Frame not captured. Camera 1 Resetting...")
                        camera_one.release()
                        camera_one = set_camera(cameraIndexF)
                        camera_one.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                        camera_one.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                        showFCam = True
                        showFrame = True
                        time.sleep(1)
                    # Check if the frame was captured successfully
                    # if ret1:
                        # Get the height and width of the frame
                        # height, width, _ = frame1
                        # if height > 0 and width > 0:
                            # Display the frame
                    cv2.imshow('Webcam 1', frame1)
                    # else:
                        # print("Frame not captured. Camera 1")    
                elif showFrame is True:
                    showFrame = False
                    camera_one.release()
                    camera_one = set_camera(cameraIndexS)  # First webcam
                    camera_one.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                    camera_one.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                    time.sleep(1)
                else:
                    ret1, frame1 = camera_one.read()
                    if not ret1:
                        print("Frame not captured. Camera 2 Resetting...")
                        camera_one.release()
                        camera_one = set_camera(cameraIndexS)  # First webcam
                        camera_one.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                        camera_one.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                        time.sleep(1)
                    # Check if the frame was captured successfully
                    # if ret1:
                        # Get the height and width of the frame
                        # height, width, _ = frame1
                        # if height > 0 and width > 0:
                            # Display the frame
                    cv2.imshow('Webcam 1', frame1)
                    # else:
                        # print("Frame not captured. Camera 2")    
                    # cv2.imshow('Webcam 1', frame1)
                
                try:
                    # if ret1:
                    # Encode the frame as JPEG
                    _, buffer = cv2.imencode('.jpg', frame1)
                    # _, bufferS = cv2.imencode('.jpg', frameS)

                    # Convert to base64 for sending
                    jpg_as_text = base64.b64encode(buffer).decode()
                    # jpg_as_text_s = base64.b64encode(bufferS).decode()

                    # Prepare the data to be sent
                    data = json.dumps({'image': jpg_as_text, 'frame_id': frame_count})
                    # dataS = json.dumps({'image_s': jpg_as_text_s, 'frame_id': frame_count})

                    # Send the frame to the server
                    await websocket.send(data)
                    # else:
                    #     print("Frame not captured.")    

                except Exception as e:
                    print(f"Websocket Error: {e}")
                    camera_one.release()

                if ret1:
                    # Optional: Receive acknowledgment from server
                    # response = await websocket.recv()
                    # print(f"Server response: {response}")
                    # json_res = json.loads(response)
                    data = firebase_app.get('control','')
                    cam_type = data['cam_type']
                    print("cam_type :: ", cam_type)  
                    # if str(cam_type) == "null":
                        # Change Camera
                    if str(cam_type) == "s":
                        showFCam = False
                        showFrame = True
                    else:
                        showFCam = True
                        camera_one.release()
                        camera_one = set_camera(cameraIndexF)  # First webcam
                        camera_one.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                        camera_one.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                        time.sleep(1)
                    # else:
                    #     showFCam = True
                    frame_count += 1
                    #time.sleep(1/24)
                else:
                    print("Frame not captured.")    


                # Break the loop if 'q' is pressed
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            except Exception as e:
                global count
                print("While Loop Error :",e)
                print("Count:", count)
                count += 1
                if count >= 5:
                    count = 0
                    camera_one.release()
                    time.sleep(1)
                    cv2.destroyAllWindows()
                    time.sleep(1)
                    # asyncio.get_event_loop().run_until_complete(send_frames())
                    # time.sleep(5)
                    break  # Exit the loop
    

def get_cpu_temperature():
    # Read the temperature from the thermal zone file
    try:
        with open("/sys/class/thermal/thermal_zone0/temp", "r") as file:
            temp_milli_celsius = int(file.read().strip())
            temp_celsius = temp_milli_celsius / 1000.0
            return temp_celsius
    except FileNotFoundError:
        print("Could not find the temperature file.")
        return None
    except Exception as e:
        print(f"An error occurred: {e}")
        return None

time.sleep(2)

set_camera_at_bottom()
set_camera_position_in_percentage(10)
time.sleep(0.5)
move_forward("1")
time.sleep(0.5)
move_forward("0")
time.sleep(0.5)
move_backward("1")
time.sleep(0.5)
move_backward("0")
time.sleep(0.5)
move_right("1")
time.sleep(0.5)
move_right("0")
time.sleep(0.5)
move_left("1")
time.sleep(0.5)
move_left("0")

threading.Thread(target=check_forward).start()
threading.Thread(target=check_backward).start()
threading.Thread(target=check_left).start()
threading.Thread(target=check_right).start()
threading.Thread(target=get_spray_data).start()
threading.Thread(target=check_water_level).start()
threading.Thread(target=main_function).start()


# Run the async function
asyncio.get_event_loop().run_until_complete(send_frames())
cv2.destroyAllWindows()

# version 1.0.5