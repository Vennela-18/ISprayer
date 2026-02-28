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

# async def websocket_handler(websocket, path):
#     """Handles WebSocket connections and sends image bytes."""
#     while True:
#         with image_lock:
#             if os.path.exists(IMAGE_PATH):
#                 with open(IMAGE_PATH, 'rb') as image_file:
#                     image_data = image_file.read()
#                     await websocket.send(image_data)
#         await asyncio.sleep(0.01)  # Small delay to control frame rate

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
#     # Start the Flask server in a separate thread
#     Thread(target=start_flask, daemon=True).start()

#     # Start the WebSocket server
#     start_websocket_server()


import os
import asyncio
import websockets
from flask import Flask, send_file
from threading import Thread, Lock

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
IMAGE_NAME = 'captured_image.jpg'
IMAGE_PATH = os.path.join(UPLOAD_FOLDER, IMAGE_NAME)

# Lock to ensure safe access to the image file
image_lock = Lock()

async def websocket_handler(websocket, path):
    """Handles WebSocket connections and sends image bytes."""
    while True:
        with image_lock:
            if os.path.exists(IMAGE_PATH):
                with open(IMAGE_PATH, 'rb') as image_file:
                    image_data = image_file.read()
                    await websocket.send(image_data)
        await asyncio.sleep(0.01)  # Small delay to control frame rate

@app.route('/image')
def serve_image():
    """Serves the image via an HTTP endpoint."""
    with image_lock:
        if os.path.exists(IMAGE_PATH):
            return send_file(IMAGE_PATH)
        else:
            return "No image found", 404

def start_flask():
    """Starts the Flask server."""
    app.run(debug=True, host='0.0.0.0', port=8080)  # Host 0.0.0.0 to listen on all available interfaces

def start_websocket_server():
    """Starts the WebSocket server."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    server = websockets.serve(websocket_handler, "0.0.0.0", 8765)  # Listen on all available interfaces
    loop.run_until_complete(server)
    loop.run_forever()

if __name__ == '__main__':
    # Start the Flask server in a separate thread
    Thread(target=start_flask, daemon=True).start()

    # Start the WebSocket server
    start_websocket_server()