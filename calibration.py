import hand_to_eye_calibration
import cv2
from pymycobot import MyCobot280
import time
import numpy as np

def get_calibration_images(poses):
    mc = MyCobot280("/dev/ttyTHS1", 1000000)

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Cannot open camera")
        return
    
    idx = 0
    for p in poses:
        print("Moving to position: ", p)
        mc.send_angles(p, 20)
        time.sleep(2)

        ret, frame = cap.read()
        if not ret:
            print("Error: failed to grab frame")
            continue

        cv2.imshow("calib", frame)
        cv2.imwrite(f"calib{idx}.png", frame)

        idx += 1
        cv2.waitKey(500)  # let imshow refresh
        time.sleep(4)

    cap.release()
    cv2.destroyAllWindows()
    mc.set_fresh_mode(1)
    mc.send_angles([0, 0, (-90), 90, 0, (-45)], 20)



def main():

    mc = MyCobot280("/dev/ttyTHS1", 1000000)

    poses = [
        [0, 0, -90, 90, 0, -45], # high
        #[-10, 0, -90, 90, 0, -45], # rotate left
        #[10, 0, -90, 90, 0, -45] # rotate slightly right

    ]

    base = [0, 0, -90, 90, 0, -45]

    for delta in range(-10, 10, 2):
        trial = [base[0]-delta, base[1], base[2], 90, 0, (-45)]
        poses.append(trial)
    for delta in [2, 5]:
        trial = [base[0], base[1]+delta, base[2], 90, 0, (-45)]
        poses.append(trial)

    sweep_positions = [
        (-30, -15, -90),
        (-20, -18, -92),
        (-10, -20, -94),
        (0, -22, -96),
        (10, -20, -94),
        (20, -18, -92),
        (30, -15, -90),
    ]
    j4, j5, j6 = 90, 0, -45
    #for j1, j2, j3 in sweep_positions:
    #    poses.append([j1, j2, j3, j4, j5, j6])

    pans = [-40, -25, -10, 0, 10, 25, 40]
    heights = [
        (-5, -60), 
        (-20, -90), 
        (-35, -120)
        ]

    wrist_perturbs = [
        (0, 0, 0),
        (5, 0, 5),
        (-5, 0, -5),
        (10, -5, 10),
        (8, 3, -8),
        (-8, -3, 8),
    ]
    BASE_J4, BASE_J5, BASE_J6 = 90, 0, -45

    for j1 in pans:
        for j2, j3 in heights:
            for wp in wrist_perturbs:
                j4 = BASE_J4 + wp[0]
                j5 = BASE_J5 + wp[1]
                j6 = BASE_J6 + wp[2]

                #pose = [j1, j2, j3, j4, j5, j6]
                #poses.append(pose)
    
    #get_calibration_images(poses)

    R_robot_list = []
    t_robot_list = []
    for p in poses:
        coords = mc.angles_to_coords(p)
        x, y, z, rx, ry, rz = coords
        t_robot = [x, y, z]
        from scipy.spatial.transform import Rotation as R
        r = R.from_euler('xyz', [rx, ry, rz], degrees=True)
        R_robot = r.as_matrix()
        R_robot_list.append(R_robot)
        t_robot_list.append(np.array(t_robot) / 1000.0)  # convert to meters

    
    camera_matrix, dist_coeffs = hand_to_eye_calibration.main()
    R_cam_list, T_cam_list = hand_to_eye_calibration.get_calibration_pairs(camera_matrix, dist_coeffs)
    print("R_cam_list: \n", R_cam_list)
    print("T_cam_list: \n", T_cam_list)
    print("R_robot_list: \n", R_robot_list)
    print("t_robot_list: \n", t_robot_list)

    np.save("R_robot.npy", np.array(R_robot_list))
    np.save("t_robot.npy", np.array(t_robot_list))
    np.save("R_cam_list.npy", np.array(R_cam_list))
    np.save("T_cam_list.npy", np.array(T_cam_list))


    

if __name__ == "__main__":
    main()