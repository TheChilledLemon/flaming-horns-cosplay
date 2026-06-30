import board
import math
import neopixel
import pwmio
import random
import supervisor
import sys
import time


COLOR = (0, 0, 255)
PIXEL = neopixel.NeoPixel(board.NEOPIXEL, 1, brightness=0.1)
LED = pwmio.PWMOut(board.A3, frequency=5000, duty_cycle=0)
TOGGLE = False

INTENSITY = 0
def setIntensity(i):
    """Sets LED intensity and stores into global variable."""
    global INTENSITY
    PIXEL[0] = tuple(c * i for c in COLOR)
    LED.duty_cycle = int(65535 * i)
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
    if supervisor.runtime.serial_bytes_available:
        user_input = sys.stdin.read(1)
        if user_input == 't':
            if TOGGLE:
                # End Animation
                uniformTransition(INTENSITY, 0, 10, 1)
                TOGGLE = False
            else:
                # Start Animation
                uniformTransition(0, 1, 10, 0.5)
                uniformTransition(1, 0.5, 10, 1)
                TOGGLE = True
            
    # Animation
    if TOGGLE:
        base_glow = getBaseGlow()
        setIntensity(max(0.2, min(1.0, base_glow)))
    else:
        setIntensity(0)
