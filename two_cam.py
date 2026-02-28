import cv2
from firebase import firebase


firebase_app = firebase.FirebaseApplication('https://rover-f1983-default-rtdb.firebaseio.com/', None)



def set_camera(source):
    vid = cv2.VideoCapture(source)
    if not vid.isOpened():
        raise IOError("Cannot open webcam")
    return vid


c = 0
if __name__ == '__main__':
    # Load Camera(s)
    camera_one = set_camera(0)  # First webcam
    camera_one.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera_one.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    while True:
        # c = c + 1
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
        
        if (c==400):#for 1 nd cammers
            camera_one.release()
            camera_one = set_camera(0)  # First webcam
            camera_one.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            camera_one.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            c=0
        
        firebase_app.put('control', 'cam_type', "null")    

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Release the camera objects
    camera_one.release()

    # Destroy all the windows
    cv2.destroyAllWindows()
