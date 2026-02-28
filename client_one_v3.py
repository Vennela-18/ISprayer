import cv2
import base64
import asyncio
import websockets
import json
import time
from firebase import firebase
import RPi.GPIO as GPIO
import threading

# WebSocket server URL
# SERVER_URL = "ws://65.0.103.96:8765"
SERVER_URL = "ws://13.201.35.112:8765"

# Initialize Firebase
firebase_app = firebase.FirebaseApplication('https://rover-f1983-default-rtdb.firebaseio.com/', None)

# Initialize the webcam
# capF = cv2.VideoCapture(0)
# capS = cv2.VideoCapture(2)
cameraIndexF = 0
cameraIndexS = 2

pre_water_level = 0

GPIO.setmode(GPIO.BCM)

# forward - 5,13
# reverse - 6,19
# left - 6,13
# right - 5,19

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

# Set up GPIO pins
GPIO.setup(FORWARD_PIN, GPIO.OUT)
GPIO.setup(BACKWARD_PIN, GPIO.OUT)
GPIO.setup(LEFT_PIN, GPIO.OUT)
GPIO.setup(RIGHT_PIN, GPIO.OUT)
GPIO.setup(SPRAY_PIN, GPIO.OUT)
GPIO.setup(STEP_PIN, GPIO.OUT)
GPIO.setup(DIR_PIN, GPIO.OUT)
GPIO.setup(WATER_LEVEL_PIN, GPIO.IN)


async def send_frames():
    async with websockets.connect(SERVER_URL) as websocket:
        frame_count = 0
        camera_one = set_camera(cameraIndexF)
        camera_one.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        camera_one.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        showFCam = True
        showFrame = True
        while True:
            try:
                # Capture frame-by-frame
                # retF, frameF = capF.read()
                # retS, frameS = capS.read()
                if showFCam:
                    ret1, frame1 = camera_one.read()
                    cv2.imshow('Webcam 1', frame1)
                elif showFrame is True:
                    showFrame = False
                    camera_one.release()
                    camera_one = set_camera(cameraIndexS)  # First webcam
                    camera_one.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                    camera_one.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                    time.sleep(1)
                else:
                    ret1, frame1 = camera_one.read()
                    cv2.imshow('Webcam 1', frame1)
                
                try:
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

                except Exception as e:
                    print(f"Websocket Error: {e}")

                finally:
                    # This block will execute no matter what
                    print("Execution completed.")

                # Optional: Receive acknowledgment from server
                response = await websocket.recv()
                print(f"Server response: {response}")
                json_res = json.loads(response)
                if str(json_res['frame_id']) == "null":
                    # Change Camera
                    if str(json_res['camera']) == "s":
                        showFCam = False
                        showFrame = True
                    else:
                        showFCam = True
                        camera_one.release()
                        camera_one = set_camera(cameraIndexF)  # First webcam
                        camera_one.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                        camera_one.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                        time.sleep(1)
                else:
                    showFCam = True
                frame_count += 1
                #time.sleep(1/24)


                # Break the loop if 'q' is pressed
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            except Exception as e:
                print("While Loop Error :",e)
                
def move_forward(data):
    if str(data) == "0":
        GPIO.output(FORWARD_PIN, GPIO.HIGH)
        GPIO.output(LEFT_PIN, GPIO.HIGH)
    else:
        GPIO.output(FORWARD_PIN, GPIO.LOW)
        GPIO.output(LEFT_PIN, GPIO.LOW)
    #print("move_forward")

def move_backward(data):
    if str(data) == "0":
        GPIO.output(BACKWARD_PIN, GPIO.HIGH)
        GPIO.output(RIGHT_PIN, GPIO.HIGH)
        
    else:
        GPIO.output(BACKWARD_PIN, GPIO.LOW)
        GPIO.output(RIGHT_PIN, GPIO.LOW)
    #print("move_backward")

def move_left(data):
    if str(data) == "0":
        GPIO.output(LEFT_PIN, GPIO.HIGH)
        GPIO.output(BACKWARD_PIN, GPIO.HIGH)
    else:
        GPIO.output(LEFT_PIN, GPIO.LOW)
        GPIO.output(BACKWARD_PIN, GPIO.LOW)
    #print("move_left")

def move_right(data):
    if str(data) == "0":
        GPIO.output(RIGHT_PIN, GPIO.HIGH)
        GPIO.output(FORWARD_PIN, GPIO.HIGH)
    else:
        GPIO.output(RIGHT_PIN, GPIO.LOW)
        GPIO.output(FORWARD_PIN, GPIO.LOW)
    #print("move_right")      

def do_spray(timeDelay):
    print("do_spre")
    GPIO.output(SPRAY_PIN, GPIO.HIGH)
    time.sleep(int(timeDelay))
    GPIO.output(SPRAY_PIN, GPIO.LOW)
    value = {"pesticide": 0}
    firebase_app.put('data', 'severity', value)


# Function to rotate the motor
def rotate_motor(steps, delay=(0.0001/3)):
    for _ in range(steps):
        print("HIGH")
        GPIO.output(STEP_PIN, GPIO.HIGH)    
        time.sleep(delay)  # Create a step pulse
        print("LOW")
        GPIO.output(STEP_PIN, GPIO.LOW)
        time.sleep(delay)  # Create a step pulse          


def check_forward():
    while True:     
        data = firebase_app.get('control','')
        forwardData = data['f']   
        backData = data['b']   
        leftData = data['l']   
        rightData = data['r']   

        if str(backData) == "0" and str(leftData) == "0" and str(rightData) == "0":
            move_forward(forwardData)

def check_backward():
    while True:        
        data = firebase_app.get('control','')
        forwardData = data['f']   
        backData = data['b']   
        leftData = data['l']   
        rightData = data['r']  
        if str(forwardData) == "0" and str(leftData) == "0" and str(rightData) == "0":
            move_backward(backData)


def check_left():
    while True:
        data = firebase_app.get('control','')
        forwardData = data['f']   
        backData = data['b']   
        leftData = data['l']   
        rightData = data['r']  
        if str(forwardData) == "0" and str(backData) == "0" and str(rightData) == "0":
            move_left(leftData)


def check_right():
    while True:
        data = firebase_app.get('control','')
        forwardData = data['f']   
        backData = data['b']   
        leftData = data['l']   
        rightData = data['r']  
        if str(forwardData) == "0" and str(leftData) == "0" and str(backData) == "0":
            move_right(rightData)                                  


def move_camera_down():
    while True:
        data = firebase_app.get('control','cam_down')
        print("cam_down :: ", data)
        if str(data) == "1":
            GPIO.output(DIR_PIN, GPIO.LOW)
            rotate_motor(5000)

def move_camera_up():
    while True:
        data = firebase_app.get('control','cam_up')
        print("cam_up :: ", data)
        if str(data) == "1":
            GPIO.output(DIR_PIN, GPIO.HIGH)
            rotate_motor(5000)            

def get_spray_data():
    while True:
        data = firebase_app.get('data','severity')
        data = data['pesticide']
        print("pesticide :: ", data)
        if int(data) > 40:
            do_spray(1)

def set_camera(source):
    vid = cv2.VideoCapture(source)
    if not vid.isOpened():
        raise IOError("Cannot open webcam")
    return vid    

def set_water_level(data):
    firebase_app.put('data', 'water_level', data)

def check_water_level():
    while True:
        pin_data = GPIO.input(WATER_LEVEL_PIN)
        if pin_data != pre_water_level:
            pre_water_level = pin_data
            set_water_level(pin_data)

threading.Thread(target=check_forward).start()
threading.Thread(target=check_backward).start()
threading.Thread(target=check_left).start()
threading.Thread(target=check_right).start()
threading.Thread(target=move_camera_down).start()
threading.Thread(target=move_camera_up).start()
threading.Thread(target=get_spray_data).start()
threading.Thread(target=check_water_level).start()

# Run the async function
asyncio.get_event_loop().run_until_complete(send_frames())

# get_control_data_from_firebase()

# Release the capture
# capF.release()
# capS.release()
cv2.destroyAllWindows()


