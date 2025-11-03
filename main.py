from pymycobot import MyCobot280
import time

if __name__ == "__main__":
    # Initialize MyCobot280 on the specified serial port
    mc = MyCobot280('/dev/ttyTHS1',1000000)
    mc.set_color(255,0,0)
    mc.send_angles([0,0,0,0,0,0],20)
    for count in range(3):
        mc.set_color(255,0,0)
        time.sleep(2)
        mc.send_angles([76,(-41),0,(-68),0,0],20)
        mc.set_color(0,255,0)
        time.sleep(2)
        mc.send_angles([0,68,0,0,59,0],20)
        mc.set_color(0,0,255)
        mc.send_angles([0,68,64,0,59,72],20)
        angles = mc.get_angles()
        print("Current angles:", angles)
        time.sleep(2)
        mc.send_angles([0,0,0,0,0,0],20)
        