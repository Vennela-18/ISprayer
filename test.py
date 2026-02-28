from firebase import firebase
firebase_app = firebase.FirebaseApplication('https://rover-f1983-default-rtdb.firebaseio.com/', None)
rightData = firebase_app.get('control',"")

print("rightData :: ", rightData['b'])

# 

import asyncio
import websockets
import json
import base64
import os
from PIL import Image
import io

# Directory to save the frames
SAVE_DIR = "received_frames"
os.makedirs(SAVE_DIR, exist_ok=True)

async def receive_frames(websocket, path):
    async for message in websocket:
        data = json.loads(message)
        image_data = base64.b64decode(data['image'])
        frame_id = data['frame_id']

        # Save the original image
        original_file_path = os.path.join(SAVE_DIR, f"frame.jpg")
        with open(original_file_path, 'wb') as f:
            f.write(image_data)

        # Create a compressed version of the image
        image = Image.open(io.BytesIO(image_data))
        compressed_file_path = os.path.join(SAVE_DIR, f"frame_compressed.jpg")
        
        # Save the compressed image (you can adjust the quality parameter)
        image.save(compressed_file_path, "JPEG", quality=50)

        await websocket.send(f"Frame {frame_id} received and saved (original and compressed)")

start_server = websockets.serve(receive_frames, "0.0.0.0", 8765)

asyncio.get_event_loop().run_until_complete(start_server)
asyncio.get_event_loop().run_forever()

# 

import cv2

def get_available_cameras(max_cameras=10):
    """
    Checks for available cameras by attempting to open them.
    :param max_cameras: Maximum number of cameras to check.
    :return: List of available camera indices.
    """
    available_cameras = []
    for i in range(max_cameras):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            available_cameras.append(i)
            cap.release()
    return available_cameras

def show_camera_frames(camera_indices):
    """
    Displays frames from available cameras in separate windows.
    :param camera_indices: List of camera indices.
    """
    captures = {idx: cv2.VideoCapture(idx) for idx in camera_indices}

    while True:
        for idx, cap in captures.items():
            ret, frame = cap.read()
            if ret:
                cv2.imshow(f"Camera {idx}", frame)
            else:
                print(f"Camera {idx} frame not available.")

        # Break the loop when 'q' is pressed
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Release all captures and close windows
    for cap in captures.values():
        cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    print("Detecting available cameras...")
    cameras = get_available_cameras()
    if cameras:
        print(f"Available cameras: {cameras}")
        show_camera_frames(cameras)
    else:
        print("No cameras detected.")

# ----------------- Switch Camera Logic -------------------------------------
import cv2
import time
import threading

global cam1

def show_camera_1():
    global cam1
    # Open both cameras
    cam1 = cv2.VideoCapture(0)

    if not cam1.isOpened():
        print("One or both cameras could not be opened.")
        cam1.release()
        return

    while True:
        ret, frame = cam1.read()
        if ret:
            cv2.imshow("Camera View", frame)
        else:
            print("Failed to read frame from the active camera.")

        # Check for 'q' key to quit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Release resources
    cam1.release()
    cv2.destroyAllWindows()

def show_camera_2():
    global cam1
    # Open both cameras
    cam1 = cv2.VideoCapture(2)

    if not cam1.isOpened():
        print("One or both cameras could not be opened.")
        cam1.release()
        return

    while True:
        ret, frame = cam1.read()
        if ret:
            cv2.imshow("Camera View", frame)
        else:
            print("Failed to read frame from the active camera.")

        # Check for 'q' key to quit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Release resources
    cam1.release()
    cv2.destroyAllWindows()    

if __name__ == "__main__":
    global cam1
    # Define the indices of the two cameras
    cam1_index = 0  # Index for the first camera
    cam2_index = 2  # Index for the second camera

    print("Starting to view cameras one by one...")
    # switch_cameras(cam1_index)
    threading.Thread(target=show_camera_1).start()
    while True:
        time.sleep(10)
        cam1.release()
        cv2.destroyAllWindows()
        threading.Thread(target=show_camera_2).start()


# 

import subprocess
import threading

def run_command1():
    while True:
        command = "fswebcam -r 640x480 --no-banner image1.jpg -d /dev/video0"
        try:
            # Run the command and capture the output
            result = subprocess.run(command, shell=True, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            
            # Print the output
            print("Output:")
            print(result.stdout)
            
            # Print any error messages
            if result.stderr:
                print("Error:")
                print(result.stderr)
        
        except subprocess.CalledProcessError as e:
            print(f"An error occurred while running the command: {e}")

def run_command2():
    while True:
        command = "fswebcam -r 640x480 --no-banner image2.jpg -d /dev/video2"
        try:
            # Run the command and capture the output
            result = subprocess.run(command, shell=True, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            
            # Print the output
            print("Output:")
            print(result.stdout)
            
            # Print any error messages
            if result.stderr:
                print("Error:")
                print(result.stderr)
        
        except subprocess.CalledProcessError as e:
            print(f"An error occurred while running the command: {e}")        

if __name__ == "__main__":
    # Example command to list files in the current directory
    command = "fswebcam -r 640x480 --no-banner image1.jpg -d /dev/video0"
    threading.Thread(target=run_command1).start()
    threading.Thread(target=run_command2).start()

# 


import cv2

def set_camera(source):
    vid = cv2.VideoCapture(source)
    if not vid.isOpened():
        raise IOError("Cannot open webcam")
    return vid
c=0
count = 0
if __name__ == '__main__':
    # Load Camera(s)
    camera_one = set_camera(2)  # First webcam
    camera_one.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera_one.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    

while True:
    if count > 500 and count < 1000:
        # Load Camera(s)
        camera_one = set_camera(2)  # First webcam
        camera_one.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        camera_one.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        ret1, frame1 = camera_one.read()
        cv2.imshow('Webcam 1', frame1)
        c=0
        
        
    if count > 100:
        # Load Camera(s)
        camera_one.release()
        camera_two = set_camera(0)  # Second webcam
        camera_two.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        camera_two.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        et2, frame2 = camera_two.read()
        cv2.imshow('Webcam 1', frame2)
        c=1
        
    count = count +1
    print("Count :: ",count)
    # Break the loop on 'q' key press
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release the camera objects
camera_one.release()
camera_two.release()

# Destroy all the windows
cv2.destroyAllWindows()








# # import cv2
# # import os
# # import asyncio
# # import websockets
# # from flask import Flask, send_file
# # from threading import Thread

# # app = Flask(__name__)
# # UPLOAD_FOLDER = 'uploads'
# # IMAGE_NAME = 'captured_image.jpg'
# # IMAGE_PATH = os.path.join(UPLOAD_FOLDER, IMAGE_NAME)

# # # Create the uploads folder if it doesn't exist
# # if not os.path.exists(UPLOAD_FOLDER):
# #     os.makedirs(UPLOAD_FOLDER)

# # async def websocket_handler(websocket, path):
# #     """Handles WebSocket connections and sends image bytes."""
# #     while True:
# #         if os.path.exists(IMAGE_PATH):
# #             with open(IMAGE_PATH, 'rb') as image_file:
# #                 image_data = image_file.read()
# #                 await websocket.send(image_data)
# #         await asyncio.sleep(0.01)  # Small delay to control frame rate

# # def capture_images():
# #     """Continuously captures frames from the camera and saves them to the uploads folder."""
# #     cap = cv2.VideoCapture(0)
# #     while True:
# #         ret, frame = cap.read()
# #         if ret:
# #             cv2.imwrite(IMAGE_PATH, frame)
# #     cap.release()

# # @app.route('/image')
# # def serve_image():
# #     """Serves the image via an HTTP endpoint."""
# #     if os.path.exists(IMAGE_PATH):
# #         return send_file(IMAGE_PATH)
# #     else:
# #         return "No image found", 404

# # def start_flask():
# #     """Starts the Flask server."""
# #     app.run(debug=True, port=5000)

# # def start_websocket_server():
# #     """Starts the WebSocket server."""
# #     loop = asyncio.new_event_loop()
# #     asyncio.set_event_loop(loop)
# #     server = websockets.serve(websocket_handler, "localhost", 8765)
# #     loop.run_until_complete(server)
# #     loop.run_forever()

# # if __name__ == '__main__':
# #     # Start the image capture process in a separate thread
# #     Thread(target=capture_images, daemon=True).start()

# #     # Start the Flask server in a separate thread
# #     Thread(target=start_flask, daemon=True).start()

# #     # Start the WebSocket server
# #     start_websocket_server()


# import cv2
# import os
# import asyncio
# import websockets
# from flask import Flask, send_file
# from threading import Thread, Lock

# app = Flask(__name__)
# UPLOAD_FOLDER = 'uploads'
# IMAGE_NAME = 'captured_image.jpg'
# IMAGE_PATH = os.path.join(UPLOAD_FOLDER, IMAGE_NAME)

# # Lock to ensure safe access to the image file
# image_lock = Lock()

# # Create the uploads folder if it doesn't exist
# if not os.path.exists(UPLOAD_FOLDER):
#     os.makedirs(UPLOAD_FOLDER)

# async def websocket_handler(websocket, path):
#     """Handles WebSocket connections and sends image bytes."""
#     while True:
#         with image_lock:
#             if os.path.exists(IMAGE_PATH):
#                 with open(IMAGE_PATH, 'rb') as image_file:
#                     image_data = image_file.read()
#                     await websocket.send(image_data)
#         await asyncio.sleep(0.01)  # Small delay to control frame rate

# def capture_images():
#     """Continuously captures frames from the camera and saves them to the uploads folder."""
#     cap = cv2.VideoCapture(0)
#     while True:
#         ret, frame = cap.read()
#         if ret:
#             with image_lock:
#                 cv2.imwrite(IMAGE_PATH, frame)
#     cap.release()

# @app.route('/image')
# def serve_image():
#     """Serves the image via an HTTP endpoint."""
#     with image_lock:
#         if os.path.exists(IMAGE_PATH):
#             return send_file(IMAGE_PATH)
#         else:
#             return "No image found", 404

# def start_flask():
#     """Starts the Flask server."""
#     app.run(debug=True, port=5000)

# def start_websocket_server():
#     """Starts the WebSocket server."""
#     loop = asyncio.new_event_loop()
#     asyncio.set_event_loop(loop)
#     server = websockets.serve(websocket_handler, "localhost", 8765)
#     loop.run_until_complete(server)
#     loop.run_forever()

# if __name__ == '__main__':
#     # Start the image capture process in a separate thread
#     Thread(target=capture_images, daemon=True).start()

#     # Start the Flask server in a separate thread
#     Thread(target=start_flask, daemon=True).start()

#     # Start the WebSocket server
#     start_websocket_server()