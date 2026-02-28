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
cap = cv2.VideoCapture(0)

GPIO.setmode(GPIO.BCM)

# forward - 5,13
# reverse - 6,19
# left - 6,13
# right - 5,19

# Define the GPIO pins
FOWARD_PIN = 5 
BACKWARD_PIN = 6 
LEFT_PIN = 13 
RIGHT_PIN = 19 
SPRAY_PIN = 24

# Define GPIO pins for DRV8825
STEP_PIN = 12   # GPIO Pin for STEP
DIR_PIN = 16    # GPIO Pin for DIR

# Set up GPIO pins
GPIO.setup(FOWARD_PIN, GPIO.OUT)
GPIO.setup(BACKWARD_PIN, GPIO.OUT)
GPIO.setup(LEFT_PIN, GPIO.OUT)
GPIO.setup(RIGHT_PIN, GPIO.OUT)
GPIO.setup(SPRAY_PIN, GPIO.OUT)
GPIO.setup(STEP_PIN, GPIO.OUT)
GPIO.setup(DIR_PIN, GPIO.OUT)


async def send_frames():
    async with websockets.connect(SERVER_URL) as websocket:
        frame_count = 0
        while True:
            # Capture frame-by-frame
            ret, frame = cap.read()

            if not ret:
                print("Failed to grab frame")
                break

            # Encode the frame as JPEG
            _, buffer = cv2.imencode('.jpg', frame)

            # Convert to base64 for sending
            jpg_as_text = base64.b64encode(buffer).decode()

            # Prepare the data to be sent
            data = json.dumps({'image': jpg_as_text, 'frame_id': frame_count})

            # Send the frame to the server
            await websocket.send(data)

            # Optional: Receive acknowledgment from server
            response = await websocket.recv()
            print(f"Server response: {response}")

            frame_count += 1
            time.sleep(1/24)


            # Break the loop if 'q' is pressed
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
def move_forward(data):
    if str(data) == "0":
        GPIO.output(FOWARD_PIN, GPIO.HIGH)
        GPIO.output(LEFT_PIN, GPIO.HIGH)
    else:
        GPIO.output(FOWARD_PIN, GPIO.LOW)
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
        GPIO.output(FOWARD_PIN, GPIO.HIGH)
    else:
        GPIO.output(RIGHT_PIN, GPIO.LOW)
        GPIO.output(FOWARD_PIN, GPIO.LOW)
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
            do_spray(2)
            #do_spray(1)
        # elif str(data) == "35":
        #     do_spray(2)
        # elif str(data) == "25":
        #     do_spray(1)
        # elif str(data) == "15":
        #     pass
        #     #do_spray(2.5)
        # elif str(data) == "10":
        #     pass

threading.Thread(target=check_forward).start()
threading.Thread(target=check_backward).start()
threading.Thread(target=check_left).start()
threading.Thread(target=check_right).start()
threading.Thread(target=move_camera_down).start()
threading.Thread(target=move_camera_up).start()
threading.Thread(target=get_spray_data).start()

# Run the async function
asyncio.get_event_loop().run_until_complete(send_frames())

# get_control_data_from_firebase()

# Release the capture
cap.release()
cv2.destroyAllWindows()


