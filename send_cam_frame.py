# send cam frame:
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
cameraIndexF = 0
cameraIndexS = 2
count = 0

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
    
# Run the async function
asyncio.get_event_loop().run_until_complete(send_frames())

# get_control_data_from_firebase()

# Release the capture
# capF.release()
# capS.release()
cv2.destroyAllWindows()