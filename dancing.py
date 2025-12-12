from pymycobot import MyCobot280
import time


if __name__ == '__main__':
    # MyCobot280 class initialization requires two parameters: serial and baud rate

    # Initialize a MyCobot280 object
    # JN version
    mc = MyCobot280("/dev/ttyTHS1",1000000)
    # Set the start time
    start = time.time()
    # Let the robot reach the specified position
    mc.send_angles([-1.49, 115, -150, 30, -33.42, 137.9], 80)
    # Determine whether it has reached the specified position
    while not mc.is_in_position([-1.49, 115, -150, 30, -33.42, 137.9], 0):
        # Let the robot resume movement
        mc.resume()
        # Let the robot move for 0.5s
        time.sleep(0.5)
        # Pause the movement of the robot
        mc.pause()
        # Determine whether the movement has timed out
        if time.time() - start > 3:
            break
    # Set the start time
    start = time.time()
    # Let the movement last for 30 seconds
    while time.time() - start < 30:
        # Let the robot reach this position quickly
        mc.send_angles([-1.49, 115, -150, 30, -33.42, 137.9], 80)
        angles = mc.get_angles()
        print("Current angles: ", angles)
        # Set the color of the light to [0,0,50]
        mc.set_color(0, 0, 50)
        time.sleep(0.7)
        # Let the robot reach this position quickly
        mc.send_angles([-1.49, 55, -150, 80, 33.42, 137.9], 80)
        # Set the color of the light to [0,50,0]
        mc.set_color(0, 50, 0) 
        time.sleep(0.7)