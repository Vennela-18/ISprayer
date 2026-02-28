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
        image_data_f = base64.b64decode(data['image_f'])
        image_data_s = base64.b64decode(data['image_s'])
        frame_id = data['frame_id']

        # Save the original image
        original_file_path_f = os.path.join(SAVE_DIR, f"frame_f.jpg")
        original_file_path_s = os.path.join(SAVE_DIR, f"frame_s.jpg")
        with open(original_file_path_f, 'wb') as f:
            f.write(image_data_f)

        with open(original_file_path_s, 'wb') as f:
            f.write(image_data_s)    

        # Create a compressed version of the image
        image_f = Image.open(io.BytesIO(image_data_f))
        compressed_file_path_f = os.path.join(SAVE_DIR, f"frame_compressed_f.jpg")

        image_s = Image.open(io.BytesIO(image_data_s))
        compressed_file_path_s = os.path.join(SAVE_DIR, f"frame_compressed_s.jpg")
        
        # Save the compressed image (you can adjust the quality parameter)
        image_f.save(compressed_file_path_f, "JPEG", quality=50)
        image_s.save(compressed_file_path_s, "JPEG", quality=50)

        await websocket.send(f"Frame {frame_id} received and saved (original and compressed)")

start_server = websockets.serve(receive_frames, "0.0.0.0", 8765)

asyncio.get_event_loop().run_until_complete(start_server)
asyncio.get_event_loop().run_forever()