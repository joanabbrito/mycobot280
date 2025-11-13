from pymycobot import MyCobot280
import time
import cv2


if __name__ == '__main__':
    # MyCobot280 class initialization requires two parameters: serial and baud rate

    # Initialize a MyCobot280 object
    cap = cv2.VideoCapture(0, cv2.CAP_V4L2)

    # JN version
    mc = MyCobot280("/dev/ttyTHS1",1000000)
    while(True):
        ret, frame = cap.read()
        if not ret:
            break
        else:
            cv2.imshow('frame', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    cap.release()
    cv2.destroyAllWindows()

    
    for i in range(3):
        mc.set_gripper_state(1, 100)
        time.sleep(2)
        mc.set_gripper_state(0, 100)
        time.sleep(2)