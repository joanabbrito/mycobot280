import numpy as np
from scipy.spatial.transform import Rotation as R
from pymycobot import MyCobot280
import cv2
import cv2.aruco as aruco
import time
import math

def point_to_table(mc):
    """Move robot to a safe initial table position."""
    mc.set_fresh_mode(1)  # Unlock robot
    mc.send_angles([0, 0, -90, 90, 0, -45], 20)  # Initial pose
    time.sleep(2)

def generate_aruco_marker(marker_id=1, size=300):
    """Generate and save an ArUco marker image."""
    aruco_dict = aruco.getPredefinedDictionary(aruco.DICT_4X4_50)
    marker = aruco.generateImageMarker(aruco_dict, marker_id, size)
    cv2.imwrite(f"marker{marker_id}.png", marker)
    print(f"Marker saved as marker{marker_id}.png")

def marker_to_robot_coords(Xc, Yc, Zc):

    R_robot_list = np.load("R_robot.npy")  # shape (N, 3, 3)
    t_robot_list = np.load("t_robot.npy")  # shape (N, 3)
    R_cam_list = np.load("R_cam_list.npy")
    t_cam_list = np.load("T_cam_list.npy")

    # Make sure translation vectors are (3,1)
    t_robot_list = [t.reshape(3, 1) for t in t_robot_list]
    t_cam_list = [t.reshape(3, 1) for t in t_cam_list]

    R_cam2robot, t_cam2robot = cv2.calibrateHandEye(
        R_cam_list,
        t_cam_list,
        R_robot_list,
        t_robot_list,
        method=cv2.CALIB_HAND_EYE_PARK
    )
    print("R_cam2robot:\n", R_cam2robot)
    print("t_cam2robot:\n", t_cam2robot)

    # Marker position in camera frame
    marker_cam = np.array([Xc, Yc, Zc]).reshape(3,1)  # column vector
    R_cam2robot = R_cam2robot.T 
    cube_pos_robot = R_cam2robot @ marker_cam + t_cam2robot
    cube_pos_robot = cube_pos_robot.flatten()  # back to 1D
    #print("Cube position in robot coordinates: ", cube_pos_robot)

    return cube_pos_robot.flatten().tolist()




def main():

    x_offset_gripper = 30 #mm
    x_offset_cam = 240 #mm
    z_offset_cam = 350 #mm
    z_offset_gripper = 30 #mm

    # Initialize robot
    mc = MyCobot280("/dev/ttyTHS1", 1000000)
    point_to_table(mc)
    time.sleep(5)

    # Initialize ArUco detector
    aruco_dict = aruco.getPredefinedDictionary(aruco.DICT_4X4_50)
    parameters = aruco.DetectorParameters()
    detector = aruco.ArucoDetector(aruco_dict, parameters)

    # Initialize camera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Cannot open camera")
        return

    marker_length = 25  # Marker length in mm
    camera_matrix = np.array([[309.31663055, 0., 365.32853649],
            [0., 305.38112847, 270.6893276 ],
            [0., 0., 1.]], dtype=np.float32)  # Example camera matrix
    dist_coeffs = np.array([0.05359077, -0.02007412, 0.00464787, 0.00450724, 0.00120485], dtype=np.float32) # assuming no lens distortion

    bool = True

    while bool:
        ret, frame = cap.read()
        if not ret:
            continue  # Skip if frame not read properly

        # Detect markers
        frame_undist = cv2.undistort(frame, camera_matrix, dist_coeffs)
        gray = cv2.cvtColor(frame_undist, cv2.COLOR_BGR2GRAY)
        corners, ids, _ = detector.detectMarkers(gray)

        if ids is not None:
            aruco.drawDetectedMarkers(frame, corners, ids)
            
            rvec, tvec, _ = aruco.estimatePoseSingleMarkers(
                corners, 
                marker_length,
                camera_matrix, 
                dist_coeffs
            )

            #print("robot position: ", mc.get_angles())
            t = tvec[0].reshape(3)
            Xc, Yc, Zc = t # Get translation vector of the first detected marker
            print("Camera coordinates: ", Xc, Yc, Zc)
            bool = False

            mc.set_gripper_state(0, 20)

            print("Marker in camera frame (m):", tvec[0])

            #cube_pos_robot = marker_to_robot_coords(Xc, Yc, Zc)

            rx, ry, rz = 0, 0, 0  # adjust depending on your gripper pose

            robot_coords = mc.get_coords()

            print("robot position: ", mc.get_coords())

            # marker_base is in metres (from T_cam2base @ marker_cam_hom)
            #cube_pos_robot = np.array(cube_pos_robot).reshape(3)   # e.g. [-0.0137, -0.2538, 0.4568]

            # 1) Convert to millimetres for MyCobot
            #cube_pos_robot = cube_pos_robot * 1000.0

            #print("Marker in base frame (mm):", cube_pos_robot)

            #print(mc.is_all_servo_enable())
            #print("robot coordinates: ", [Xc+240, Yc, 340-Zc, robot_coords[3], robot_coords[4], robot_coords[5]])
            #mc.send_coords([Xc+240, Yc, robot_coords[2], robot_coords[3], robot_coords[4], robot_coords[5]], 50, 0)
            time.sleep(5)
            

            #print("robot coordinates: ", [Xc, current_coords[1], current_coords[2], current_coords[3], current_coords[4], current_coords[5]])
            

            current_angles = mc.get_angles()
            #print(current_coords)
            mc.send_angles([current_angles[0], current_angles[1], current_angles[2], 0, current_angles[4], current_angles[5]], 70)  # Initial pose
            time.sleep(5)
            current_coords = mc.get_coords()
            mc.send_coords([Xc+240+70, current_coords[1], current_coords[2], current_coords[3], current_coords[4], current_coords[5]], 70, 0)
            time.sleep(3)
            current_coords = mc.get_coords()
            mc.send_coords([current_coords[0], current_coords[1], 90, current_coords[3], current_coords[4], current_coords[5]], 70, 0)

            time.sleep(5)
            

            
            #time.sleep(10)

            current_angles = mc.get_angles()
            current_angles[3] = 0

            #mc.send_angles(current_angles, 30)

            time.sleep(3)

            print("robot current angles: ", mc.get_angles())

            mc.set_gripper_state(1, 70)

            #pick_cube(cube_pos_robot[0], cube_pos_robot[1], cube_pos_robot[2], mc)

            #cv2.drawFrameAxes(frame, camera_matrix, dist_coeffs, 
            #    rvec[0], tvec[0], marker_length)

            # Release resources
            cap.release()
            cv2.destroyAllWindows()

        # Show camera feed
        cv2.imshow("Aruco Detection", frame)

        # Press 'q' to quit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break





# --- Function: geometric IK for MyCobot 280 ---
def compute_ik(x_tcp, y_tcp, z_tcp):
    L1 = 110.4  # Upper arm length in mm
    L2 = 96  # Forearm length in mm
    base_height = 135  # height of base from table in mm

    


    # Joint 1: base rotation
    joint1 = math.degrees(math.atan2(y_tcp, x_tcp))
    
    # Planar distance
    r = math.sqrt(x_tcp**2 + y_tcp**2)
    h = z_tcp - base_height

    # Law of cosines for elbow
    D = (r**2 + h**2 - L1**2 - L2**2) / (2 * L1 * L2)
    if abs(D) > 1:
        raise ValueError("Target out of reach")
    joint3 = math.degrees(math.atan2(math.sqrt(1 - D**2), D))
    
    # Shoulder joint
    joint2 = math.degrees(math.atan2(h, r) - math.atan2(L2 * math.sin(math.radians(joint3)),
                                                         L1 + L2 * math.cos(math.radians(joint3))))
    
    # Wrist joints fixed for downward gripper
    joint4 = 0
    joint5 = 90
    joint6 = 0

    return [joint1, joint2, joint3, joint4, joint5, joint6]

# --- Function: pick cube ---
def pick_cube(Xc, Yc, Zc, mc):
    # --- Camera offset ---
    dx = 25  # mm forward
    dy = 0
    dz = 10  # mm above gripper

    # Convert camera coords (meters) to TCP coords (mm)
    x_tcp = Xc * 1000 + dx
    y_tcp = Yc * 1000 + dy
    z_tcp = Zc * 1000 + dz

    Z_max = 250  # mm
    z_tcp = min(z_tcp, Z_max)

    # Pre-grasp offset (approach along Z)
    approach_offset = 30  # mm
    z_approach = z_tcp + approach_offset

    # --- Compute joint angles ---
    joints_pre = compute_ik(x_tcp, y_tcp, z_approach)
    joints_grasp = compute_ik(x_tcp, y_tcp, z_tcp)

    # --- Move robot ---
    mc.send_angles(joints_pre, 50)  # approach
    time.sleep(2)

    mc.send_angles(joints_grasp, 30)  # grasp
    time.sleep(1)

    # Close gripper
    mc.set_gripper_state(1, 70)
    time.sleep(1)

    # Lift up
    z_lift = z_tcp + 50  # lift 50 mm
    joints_lift = compute_ik(x_tcp, y_tcp, z_lift)
    mc.send_angles(joints_lift, 50)
    time.sleep(2)



if __name__ == "__main__":
    main()
