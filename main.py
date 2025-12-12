from pymycobot import MyCobot280
import time
import cv2
import glob
import os
from grab_object import point_to_table

def main():
    # Initialize MyCobot280
    mc = MyCobot280('/dev/ttyTHS1', 1000000)
    mc.set_fresh_mode(1)  # Unlock robot
    mc.power_on()
    #point_to_table(mc)
    #time.sleep(5)
    #coords = mc.get_coords()
    #mc.send_coords([0, 0, 0, 0, 0, 0], 20)  # Initial pose
    #mc.send_angles(1, 40, 20)
    #point_to_table(mc)
    #current_angles = mc.get_angles()
    #print(current_coords)
    mc.send_angles([0, 90, 0, 0, 0, 168], 50, 0)  # Initial pose
    #time.sleep(5)
    #current_coords = mc.get_coords()
    #mc.send_coords([current_coords[0], current_coords[1], 90, current_coords[3], current_coords[4], current_coords[5]], 50)
    #mc.send_coords([50, 50, 50, 179.25, 1.36, -44.83], 50)
    #time.sleep(3)
    #print(mc.get_angles())
    #current_coords = mc.get_coords()
    #print(current_coords)
    #time.sleep(5)
    #mc.send_coords([50, 0, 100, 0, 0, 0], 50, 0)
    time.sleep(5)
    print(mc.get_angles())

   


    
def find_corners():
    print("Current working directory:", os.getcwd())

    images = glob.glob('calib*.png')

    print("Found images:", images)

    CHECKERBOARD = (6, 5)
    images.sort()
    print(images)

    for fname in images:
        img = cv2.imread(fname)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        cv2.imshow('gray', gray)
        cv2.waitKey(0)

        ret, corners = cv2.findChessboardCorners(
            gray, CHECKERBOARD,
            cv2.CALIB_CB_ADAPTIVE_THRESH + cv2.CALIB_CB_NORMALIZE_IMAGE
        ) 

        print(f"{fname}: corners found? {ret}")
        if ret:
            cv2.drawChessboardCorners(img, CHECKERBOARD, corners, ret)
            cv2.imshow('Corners', img)
            cv2.waitKey(500)
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()

        