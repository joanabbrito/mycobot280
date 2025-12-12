from pymycobot import MyCobot280
import time

def ThumpUpAction(self):
    self.send_angles([0.96, 86.22, -98.26, 10.54, 86.92, -2.37], 60)
    time.sleep(1.5)
    for count in range(3):
        self.send_angles([76, 2.46, (-8.17), 4.3, 88.94, 0.26], 70)
        time.sleep(0.5)
        self.send_angles([76, 30.32, (-45.79), (-46.84), 97.38, 0.35], 70)
        time.sleep(0.5)
    self.send_angles([76, 2.46, (-8.17), 4.3, 88.94, 0.26], 70)
    time.sleep(0.5)
    self.send_angles([76, 86.22, -98.26, 10.54, 86.92, -2.37], 60)


if __name__ == '__main__':
    # MyCobot280 class initialization requires two parameters: serial and baud rate

    # Initialize a MyCobot280 object
    # JN version
    mc = MyCobot280("/dev/ttyTHS1",1000000)
    # Set the start time
    start = time.time()
    ThumpUpAction(mc)


