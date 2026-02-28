# import cv2
# import os
# import asyncio
# from threading import Lock

# UPLOAD_FOLDER = 'uploads'
# IMAGE_NAME = 'captured_image.jpg'
# IMAGE_PATH = os.path.join(UPLOAD_FOLDER, IMAGE_NAME)

# # Lock to ensure safe access to the image file
# image_lock = Lock()

# def capture_images():
#     """Continuously captures frames from the camera and saves them to the uploads folder."""
#     cap = cv2.VideoCapture(0)
#     while True:
#         ret, frame = cap.read()
#         if ret:
#             with image_lock:
#                 cv2.imwrite(IMAGE_PATH, frame)
#     cap.release()

# if __name__ == '__main__':
#     asyncio.run(capture_images())

import cv2
import os
import asyncio
import websockets
from threading import Lock

UPLOAD_FOLDER = 'uploads'
IMAGE_NAME = 'captured_image.jpg'
IMAGE_PATH = os.path.join(UPLOAD_FOLDER, IMAGE_NAME)

# Lock to ensure safe access to the image file
image_lock = Lock()

def capture_images():
    """Continuously captures frames from the camera and saves them to the uploads folder."""
    cap = cv2.VideoCapture(0)
    while True:
        ret, frame = cap.read()
        if ret:
            with image_lock:
                if not os.path.exists(UPLOAD_FOLDER):
                    os.makedirs(UPLOAD_FOLDER)
                cv2.imwrite(IMAGE_PATH, frame)
    cap.release()

async def send_images():
    """Connects to the WebSocket server and sends image bytes."""
    async with websockets.connect('ws://your-lightsail-ip:8765') as websocket:
        while True:
            with image_lock:
                if os.path.exists(IMAGE_PATH):
                    with open(IMAGE_PATH, 'rb') as image_file:
                        image_data = image_file.read()
                        await websocket.send(image_data)
            await asyncio.sleep(0.1)  # Adjust this delay to control frame rate

if __name__ == '__main__':
    # Start the image capture process in a separate thread
    from threading import Thread
    Thread(target=capture_images, daemon=True).start()

    # Run the send_images coroutine
    asyncio.run(send_images())
