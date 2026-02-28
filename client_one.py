import cv2
import base64
import asyncio
import websockets
import json
import time
from firebase import firebase


# WebSocket server URL
# SERVER_URL = "ws://65.0.103.96:8765"
SERVER_URL = "ws://13.201.107.78:8765"
firebase_app = firebase.FirebaseApplication('https://rover-f1983-default-rtdb.firebaseio.com/', None)

# Global websocket connection
websocket_connection = None
frame_count = 0

def set_camera(source):
    vid = cv2.VideoCapture(source)
    if not vid.isOpened():
        raise IOError("Cannot open webcam")
    return vid

async def initialize_connection():
    """Initialize and return a WebSocket connection"""
    global websocket_connection
    websocket_connection = await websockets.connect(SERVER_URL)
    return websocket_connection

async def stream_frame(frame, frame_id=None):
    """Stream a single frame over the WebSocket connection"""
    global websocket_connection, frame_count
    
    if websocket_connection is None:
        websocket_connection = await initialize_connection()
    
    if frame_id is None:
        frame_id = frame_count
        frame_count += 1
        
    try:
        # Encode the frame as JPEG
        _, buffer = cv2.imencode('.jpg', frame)

        # Convert to base64 for sending
        jpg_as_text = base64.b64encode(buffer).decode()

        # Prepare the data to be sent
        data = json.dumps({'image': jpg_as_text, 'frame_id': frame_id})

        # Send the frame to the server
        await websocket_connection.send(data)

        # Optional: Receive acknowledgment from server
        response = await websocket_connection.recv()
        print(f"Server response: {response}")
        
        return True
    except Exception as e:
        print(f"Error streaming frame: {e}")
        # Try to reconnect on failure
        websocket_connection = None
        return False

async def send_frames():
    """Example function showing how to capture and stream frames from a webcam"""
    # Initialize the webcam
    cap = cv2.VideoCapture(0)
    c = 0
    camera_one = set_camera(0)  # First webcam
    camera_one.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera_one.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    while True:
        # Capture frame-by-frame
        data = firebase_app.get('control','')
        cam_type = data['cam_type']
        print("cam_type :: ", cam_type)
        
        if( cam_type != "null"):
            if(c>200):
                c=400
            if(c<200):
                c=200
        
        if(c<200):
            ret1, frame1 = camera_one.read()
            # Display the resulting frames
            cv2.imshow('Webcam 1', frame1)
            success = await stream_frame(frame1)
            if not success:
            # If streaming failed, try to reconnect
                await initialize_connection()
        
            time.sleep(1/24)

        if(c==200):#for 2 nd cammers
            camera_one.release()

            camera_one = set_camera(2)  # First webcam
            camera_one.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            camera_one.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            c=201

        if (c >200):
            ret1, frame1 = camera_one.read()
            # Display the resulting frames
            cv2.imshow('Webcam 1', frame1)
            success = await stream_frame(frame1)
            if not success:
            # If streaming failed, try to reconnect
                await initialize_connection()
        
            time.sleep(1/24)
        
        if (c==400):#for 1 nd cammers
            camera_one.release()
            camera_one = set_camera(0)  # First webcam
            camera_one.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            camera_one.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            c=0
        
        firebase_app.put('control', 'cam_type', "null")    


        # if not ret:
        #     print("Failed to grab frame")
        #     break
        
        # Stream the captured frame
        

        # Break the loop if 'q' is pressed
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    # Release the capture
    cap.release()
    cv2.destroyAllWindows()
    
    # Close the WebSocket connection
    if websocket_connection:
        await websocket_connection.close()

# Usage example for the main webcam streaming function
if __name__ == "__main__":
    # Run the async function
    asyncio.get_event_loop().run_until_complete(send_frames())
