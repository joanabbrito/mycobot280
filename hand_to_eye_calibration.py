import cv2
import numpy as np
import glob
import os


def get_calibration_pairs(camera_matrix, dist_coeffs):
    # Checkerboard dimensions (inner corners)
    CHECKERBOARD = (5, 4)
    square_size = 0.0055  # meters

    # Prepare 3D points in real world space
    objp = np.zeros((CHECKERBOARD[0] * CHECKERBOARD[1], 3), np.float32)
    objp[:, :2] = np.mgrid[0:CHECKERBOARD[0], 0:CHECKERBOARD[1]].T.reshape(-1, 2)
    objp *= square_size

    objpoints = []
    imgpoints = []

    images = glob.glob('calib*.png')
    if not images:
        print("No images found matching 'calib*.jpg'")
        return

    R_cam_list = []
    T_cam_list = []

    for fname in images:
        img = cv2.imread(fname)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # Use adaptive flags for better detection
        ret, corners = cv2.findChessboardCorners(
            gray, CHECKERBOARD,
            cv2.CALIB_CB_ADAPTIVE_THRESH + cv2.CALIB_CB_NORMALIZE_IMAGE
        )

        if ret:
            # Refine corners
            criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
            corners2 = cv2.cornerSubPix(gray, corners, (11, 11), (-1, -1), criteria)
            imgpoints.append(corners2)
            objpoints.append(objp)

            # points for calibration
            ret, rvec, tvec = cv2.solvePnP(objp, corners2, camera_matrix, dist_coeffs)

            print("Rotation vector:\n", rvec)
            print("Translation vector:\n", tvec)

            R_cam, _ = cv2.Rodrigues(rvec)
            R_cam_list.append(R_cam)
            T_cam_list.append(tvec)
        else:
            print(f"No corners detected in {fname}")

    if not objpoints:
        print("No corners detected in any image. Calibration failed.")
        return


    return R_cam_list, T_cam_list


def main():
    # Checkerboard dimensions (inner corners)
    CHECKERBOARD = (5, 4)
    square_size = 0.0055  # meters

    # Prepare 3D points in real world space
    objp = np.zeros((CHECKERBOARD[0] * CHECKERBOARD[1], 3), np.float32)
    objp[:, :2] = np.mgrid[0:CHECKERBOARD[0], 0:CHECKERBOARD[1]].T.reshape(-1, 2)
    objp *= square_size

    objpoints = []
    imgpoints = []

    images = glob.glob('calib*.png')
    if not images:
        print("No images found matching 'calib*.jpg'")
        return

    os.makedirs("calib_output", exist_ok=True)

    for fname in images:
        img = cv2.imread(fname)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # Use adaptive flags for better detection
        ret, corners = cv2.findChessboardCorners(
            gray, CHECKERBOARD,
            cv2.CALIB_CB_ADAPTIVE_THRESH + cv2.CALIB_CB_NORMALIZE_IMAGE
        )

        if ret:
            # Refine corners
            criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
            corners2 = cv2.cornerSubPix(gray, corners, (11, 11), (-1, -1), criteria)
            imgpoints.append(corners2)
            objpoints.append(objp)

            # Draw and save the corners
            cv2.drawChessboardCorners(img, CHECKERBOARD, corners2, ret)
            out_fname = os.path.join("calib_output", os.path.basename(fname))
            cv2.imwrite(out_fname, img)
            print(f"Corners detected in {fname}, saved annotated image to {out_fname}")
        else:
            print(f"No corners detected in {fname}")

    if not objpoints:
        print("No corners detected in any image. Calibration failed.")
        return

    # Perform camera calibration
    ret, camera_matrix, dist_coeffs, rvecs, tvecs = cv2.calibrateCamera(
        objpoints, imgpoints, gray.shape[::-1], None, None
    )

    print("\nCamera matrix:\n", camera_matrix)
    print("\nDistortion coefficients:\n", dist_coeffs)
    print(f"\nCalibration reprojection error: {ret:.6f}")

    return camera_matrix, dist_coeffs

if __name__ == "__main__":
    main()

