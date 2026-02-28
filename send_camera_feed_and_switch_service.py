import cv2
import base64
import asyncio
import websockets
import json
import time
from firebase import firebase
from services.config_service import ConfigService
from services.global_service import GlobalService

class SendCameraFeedAndSwitchService:
    firebase_app = firebase.FirebaseApplication(ConfigService.FIREBASE_URL, None)
    
    # Global variables
    websocket_connection = None
    frame_count = 0
    
    @staticmethod
    def set_camera(source):
        """Set up and return a camera source with specified settings"""
        try:
            vid = cv2.VideoCapture(source)
            if not vid.isOpened():
                error_msg = f"Cannot open camera source: {source}"
                # print(error_msg)
                GlobalService.log_error(
                    error_message=error_msg,
                    error_source="SendCameraFeedAndSwitchService.set_camera",
                    error_type="Camera Error"
                )
                raise IOError(error_msg)
            
            # Set resolution
            vid.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            vid.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            
            print(f"Camera {source} initialized successfully")
            return vid
        except Exception as e:
            error_msg = f"Error setting up camera {source}: {e}"
            # print(error_msg)
            GlobalService.log_error(
                error_message=error_msg,
                error_source="SendCameraFeedAndSwitchService.set_camera",
                error_type="Camera Initialization Error",
                exception=e
            )
            raise
    
    @staticmethod
    async def initialize_connection():
        """Initialize and return a WebSocket connection"""
        try:
            SendCameraFeedAndSwitchService.websocket_connection = await websockets.connect(
                ConfigService.SERVER_URL
            )
            print(f"WebSocket connection established to {ConfigService.SERVER_URL}")
            return SendCameraFeedAndSwitchService.websocket_connection
        except Exception as e:
            error_msg = f"Error initializing WebSocket connection: {e}"
            # print(error_msg)
            GlobalService.log_error(
                error_message=error_msg,
                error_source="SendCameraFeedAndSwitchService.initialize_connection",
                error_type="WebSocket Connection Error",
                exception=e
            )
            return None
    
    @staticmethod
    async def stream_frame(frame, frame_id=None):
        """Stream a single frame over the WebSocket connection"""
        try:
            if SendCameraFeedAndSwitchService.websocket_connection is None:
                SendCameraFeedAndSwitchService.websocket_connection = await SendCameraFeedAndSwitchService.initialize_connection()
                if SendCameraFeedAndSwitchService.websocket_connection is None:
                    error_msg = "Failed to initialize WebSocket connection for streaming"
                    # print(error_msg)
                    GlobalService.log_error(
                        error_message=error_msg,
                        error_source="SendCameraFeedAndSwitchService.stream_frame",
                        error_type="WebSocket Connection Error"
                    )
                    return False
            
            if frame_id is None:
                frame_id = SendCameraFeedAndSwitchService.frame_count
                SendCameraFeedAndSwitchService.frame_count += 1
                
            # Encode the frame as JPEG
            _, buffer = cv2.imencode('.jpg', frame)

            # Convert to base64 for sending
            jpg_as_text = base64.b64encode(buffer).decode()

            # Prepare the data to be sent
            data = json.dumps({'image': jpg_as_text, 'frame_id': frame_id})

            # Send the frame to the server
            await SendCameraFeedAndSwitchService.websocket_connection.send(data)

            # Receive acknowledgment from server
            response = await SendCameraFeedAndSwitchService.websocket_connection.recv()
            print(f"Server response: {response}")
            
            return True
        except websockets.exceptions.ConnectionClosed as e:
            error_msg = f"WebSocket connection closed: {e}"
            # print(error_msg)
            GlobalService.log_error(
                error_message=error_msg,
                error_source="SendCameraFeedAndSwitchService.stream_frame",
                error_type="WebSocket Disconnection Error",
                exception=e
            )
            # Try to reconnect on failure
            SendCameraFeedAndSwitchService.websocket_connection = None
            return False
        except Exception as e:
            error_msg = f"Error streaming frame: {e}"
            # print(error_msg)
            GlobalService.log_error(
                error_message=error_msg,
                error_source="SendCameraFeedAndSwitchService.stream_frame",
                error_type="Frame Streaming Error",
                exception=e
            )
            # Try to reconnect on failure
            SendCameraFeedAndSwitchService.websocket_connection = None
            return False
    
    @staticmethod
    async def switch_camera(current_camera_index, new_camera_index):
        """Switch from current camera to a new camera"""
        try:
            if current_camera_index == new_camera_index:
                return None
                
            print(f"Switching camera from index {current_camera_index} to {new_camera_index}")
            
            # Release current camera
            current_camera = SendCameraFeedAndSwitchService.set_camera(current_camera_index)
            current_camera.release()
            
            # Set up new camera
            new_camera = SendCameraFeedAndSwitchService.set_camera(new_camera_index)
            print(f"Successfully switched to camera {new_camera_index}")
            return new_camera
        except Exception as e:
            error_msg = f"Error switching camera from {current_camera_index} to {new_camera_index}: {e}"
            # print(error_msg)
            GlobalService.log_error(
                error_message=error_msg,
                error_source="SendCameraFeedAndSwitchService.switch_camera",
                error_type="Camera Switching Error",
                exception=e
            )
            return None
    
    @staticmethod
    async def send_frames_with_switching():
        """Main function to capture and stream frames with camera switching capability"""
        camera = None
        try:
            # Initialize the first camera (index 0)
            camera = SendCameraFeedAndSwitchService.set_camera(0)
            camera_index = 0
            print("Starting camera streaming service")
            
            while True:
                try:
                    # Check Firebase for camera switch command
                    data = SendCameraFeedAndSwitchService.firebase_app.get('control', '')
                    cam_type = data.get('cam_type', 'null')
                    print(f"Camera type from Firebase: {cam_type}")
                    
                    # Handle camera switching if needed
                    if (cam_type != "null"):
                        try:
                            # Reset the Firebase value to prevent continuous switching
                            SendCameraFeedAndSwitchService.firebase_app.put('control', 'cam_type', "null")
                            
                            # Switch to camera index 2 if currently on camera 0, or vice versa
                            new_index = 2 if camera_index == 0 else 0
                            
                            # Release current camera
                            camera.release()
                            
                            # Set up new camera
                            camera = SendCameraFeedAndSwitchService.set_camera(new_index)
                            camera_index = new_index
                            print(f"Camera switched to index {camera_index}")
                        except Exception as e:
                            error_msg = f"Error during camera switching: {e}"
                            # print(error_msg)
                            GlobalService.log_error(
                                error_message=error_msg,
                                error_source="SendCameraFeedAndSwitchService.send_frames_with_switching",
                                error_type="Camera Switching Error",
                                exception=e
                            )
                            # If switching fails, try to revert to previous camera
                            try:
                                camera = SendCameraFeedAndSwitchService.set_camera(camera_index)
                            except:
                                # If that fails too, just continue and we'll try again on next loop
                                pass
                    
                    # Capture frame
                    ret, frame = camera.read()
                    if not ret:
                        error_msg = f"Failed to grab frame from camera {camera_index}"
                        # print(error_msg)
                        GlobalService.log_error(
                            error_message=error_msg,
                            error_source="SendCameraFeedAndSwitchService.send_frames_with_switching",
                            error_type="Frame Capture Error"
                        )
                        continue
                    
                    # Stream the captured frame
                    success = await SendCameraFeedAndSwitchService.stream_frame(frame)
                    if not success:
                        # If streaming failed, try to reconnect
                        await SendCameraFeedAndSwitchService.initialize_connection()
                    
                    # Break the loop if 'q' is pressed
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break
                    
                except Exception as e:
                    error_msg = f"Error in main streaming loop: {e}"
                    # print(error_msg)
                    GlobalService.log_error(
                        error_message=error_msg,
                        error_source="SendCameraFeedAndSwitchService.send_frames_with_switching",
                        error_type="Streaming Loop Error",
                        exception=e
                    )
                    # Sleep to prevent tight loop on error
                    await asyncio.sleep(1)
            
        except Exception as e:
            error_msg = f"Fatal error in camera streaming service: {e}"
            # print(error_msg)
            GlobalService.log_error(
                error_message=error_msg,
                error_source="SendCameraFeedAndSwitchService.send_frames_with_switching",
                error_type="Fatal Camera Service Error",
                exception=e
            )
        finally:
            # Clean up
            if camera is not None:
                camera.release()
            if SendCameraFeedAndSwitchService.websocket_connection:
                try:
                    await SendCameraFeedAndSwitchService.websocket_connection.close()
                    print("WebSocket connection closed")
                except Exception as e:
                    error_msg = f"Error closing WebSocket connection: {e}"
                    # print(error_msg)
                    GlobalService.log_error(
                        error_message=error_msg,
                        error_source="SendCameraFeedAndSwitchService.send_frames_with_switching",
                        error_type="WebSocket Cleanup Error",
                        exception=e
                    )
    
    @staticmethod
    def send_camera_feed_and_switch(camera_feed, switch_state):
        """Original method, kept for backward compatibility"""
        try:
            # This is the original method, but since it's using self incorrectly for a static method,
            # we'll keep it but mark it as deprecated
            print("Warning: This method is deprecated. Use the new async methods instead.")
        except Exception as e:
            error_msg = "Error in deprecated method"
            # print(error_msg)
            GlobalService.log_error(
                error_message=error_msg,
                error_source="SendCameraFeedAndSwitchService.send_camera_feed_and_switch",
                error_type="Deprecated Method Error",
                exception=e
            )