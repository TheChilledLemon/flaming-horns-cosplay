import alarm
import board
import espnow
import math
import pwmio
import random
import sys
import time
import wifi

# LOGICAL GLOBAL VARIABLES
COLOR = (0, 0, 255)
LED_A = pwmio.PWMOut(board.A0, frequency=5000, duty_cycle=0)
LED_B = pwmio.PWMOut(board.A3, frequency=5000, duty_cycle=0)
TOGGLE = False

# CONNECTION GLOBAL VARIABLES
wifi.radio.enabled = True
wifi.radio.start_ap("NULL", channel=6)
wifi.radio.stop_ap()
ESP_INSTANCE = espnow.ESPNow()
ALLOWED_SENDER = b"\xxx\xxx\xxx\xxx\xxx\xxx"
PEER = espnow.Peer(mac=ALLOWED_SENDER, channel=6)
ESP_INSTANCE.peers.append(PEER)

INTENSITY = 0
def setIntensity(i):
    """Sets LED intensity and stores into global variable."""
    global INTENSITY
    LED_A.duty_cycle = int(65535 * i)
    LED_A.duty_cycle = int(65535 * i)
    INTENSITY = i

def uniformTransition(startIntensity, targetIntensity, step, durationSec):
    """Transitions from start to target intestity with the given number of steps in the duration provided."""
    distance = targetIntensity - startIntensity
    stepDistance = distance / step
    stepTime = durationSec / step
    currentBrightness = startIntensity

    for i in range(step):
        currentBrightness += stepDistance
        setIntensity(currentBrightness)
        time.sleep(stepTime)
    setIntensity(targetIntensity)

def getBaseGlow():
    animationSpeed = 10
    waveSpeedA = 1
    waveSpeedB = 0.7
    waveSpeedC = 1.5
    t = time.monotonic() * animationSpeed
    base_glow = (math.sin(t) + math.sin(t * 0.7) + math.sin(t * 1.5)) / 3
    
    # Map the sine wave to a 0.0 to 1.0 range
    return (base_glow + 1) / 2 

while True:
    # Toggle
    if ((packet := ESP_INSTANCE.read())
        and packet.mac == ALLOWED_SENDER
        and packet.msg == b"TOGGLE"
       ):
        ESP_INSTANCE.send("ACK", PEER)
            
        if TOGGLE:
            # End Animation
            uniformTransition(INTENSITY, 0, 10, 1)
            TOGGLE = False
        else:
            # Start Animation
            uniformTransition(0, 1, 10, 0.5)
            uniformTransition(1, 0.5, 10, 1)
            TOGGLE = True

        # Clear the buffer
        while ESP_INSTANCE:
            ESP_INSTANCE.read()
        
    # Animation
    if TOGGLE:
        base_glow = getBaseGlow()
        setIntensity(max(0.2, min(1.0, base_glow)))
    else:
        time_alarm = alarm.time.TimeAlarm(monotonic_time=time.monotonic() + 2.0)
        alarm.light_sleep_until_alarms(time_alarm)
