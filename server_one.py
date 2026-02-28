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

# Set to keep track of connected clients
connected_clients = set()

async def receive_frames(websocket, path):
    # Register the new client
    connected_clients.add(websocket)
    try:
        async for message in websocket:
            data = json.loads(message)
            if str(data['frame_id']) != "null":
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

                # Notify all connected clients
                message_to_send = f"Frame {frame_id} received and saved (original and compressed)"
                # await send_to_all_clients(message_to_send)
                await websocket.send(json.dumps({'frame_id':frame_id}))
            else:
                print("Message :: ", message)
                await send_to_all_clients(message)
    except Exception as e:
        print(f"Error: {e}")
    finally:
        # Unregister the client when it disconnects
        connected_clients.remove(websocket)

async def send_to_all_clients(message):
    # Send a message to all connected clients
    for client in connected_clients:
        try:
            await client.send(message)
        except (websockets.exceptions.ConnectionClosed, Exception) as e:
            print(f"Failed to send message to a client: {e}")

start_server = websockets.serve(receive_frames, "0.0.0.0", 8765)

asyncio.get_event_loop().run_until_complete(start_server)
asyncio.get_event_loop().run_forever()