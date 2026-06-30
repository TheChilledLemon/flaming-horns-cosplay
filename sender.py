import alarm
import board
import digitalio
import espnow
import neopixel
import time
import wifi

ALLOWED_RECEIVER = b"\xxx\xxx\xxx\xxx\xxx\xxx"
PIXEL = neopixel.NeoPixel(board.NEOPIXEL, 1, brightness=0.1)

# Check if cold boot or actual wake up by button.
if alarm.wake_alarm is not None:
    PIXEL[0] = (0, 0, 255)
    # Init Connections
    wifi.radio.enabled = True
    wifi.radio.start_ap("NULL", channel=6)
    wifi.radio.stop_ap()
    espInstance = espnow.ESPNow()
    peer = espnow.Peer(mac=ALLOWED_RECEIVER, channel=6)
    espInstance.peers.append(peer)

    # Send Loop
    startTime = time.monotonic()
    while time.monotonic() - startTime < 2.5:
        espInstance.send("TOGGLE", peer)

        if (
            (packet := espInstance.read())
            and packet.mac == ALLOWED_RECEIVER
            and packet.msg == b"ACK"
        ):
            PIXEL[0] = (255, 0, 0)
            break
        time.sleep(0.01)

    # Wait for button release.
    button = digitalio.DigitalInOut(board.BUTTON)
    button.switch_to_input(pull=digitalio.Pull.UP)
    while not button.value:
        time.sleep(0.01)
    button.deinit()

# Sleep until button is pressed.
wifi.radio.enabled = False
PIXEL[0] = (0, 0, 0)
pinAlarm = alarm.pin.PinAlarm(pin=board.BUTTON, value=False, pull=True)
alarm.exit_and_deep_sleep_until_alarms(pinAlarm)
