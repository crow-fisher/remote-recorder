import time
import gpiod
from gpiod.line import Direction, Value
from sys import argv 
import subprocess

from datetime import timedelta

from gpiod.edge_event import EdgeEvent
from gpiod.line import Bias, Edge

import shlex, subprocess

LED_GREEN = 17
LED_BLUE = 27
LED_RED = 10

INPUT_GREEN = 13
INPUT_RED = 19
INPUT_BLUE = 26

CHIP_PATH = "/dev/gpiochip0"
NAME = argv[0].replace(".py", "")

LAST_STATE_CHANGE = 0

recording = False

state = {
    INPUT_GREEN: [],
    INPUT_BLUE: [],
    INPUT_RED: []
}

io_map = {
    INPUT_GREEN: LED_GREEN,
    INPUT_RED: LED_RED,
    INPUT_BLUE: LED_BLUE
}

recordProc = None 

def startRecording():
    global recordProc
    cmd = f"nohup arecord --format=cd /home/justin/output/{time.time()}.wav > /dev/null 2>&1 & echo $! > run.pid"
    args = shlex.split(cmd)
    recordProc = subprocess.Popen(args)

    ledBlink(LED_RED, True)
    time.sleep(.2)
    ledBlink(LED_RED, False)
    time.sleep(.2)

    ledBlink(LED_RED, True)
    time.sleep(.2)
    ledBlink(LED_RED, False)
    time.sleep(.2)

    ledBlink(LED_RED, True)
    time.sleep(.2)
    ledBlink(LED_RED, False)
    time.sleep(.2)


def stopRecording():
    global recordProc
    print("Killing recordProc with pid ", recordProc.pid)
    recordProc.kill()

    ledBlink(LED_RED, True)
    time.sleep(.4)
    ledBlink(LED_RED, False)
    time.sleep(.4)

    ledBlink(LED_RED, True)
    time.sleep(.4)
    ledBlink(LED_RED, False)
    time.sleep(.4)



def ledBlink(led, toggle):
    with gpiod.request_lines(
        CHIP_PATH,
        consumer=NAME,
        config={
            led: gpiod.LineSettings(
                direction=Direction.OUTPUT, output_value=Value.ACTIVE
            )
        },
    ) as request:
        request.set_value(led, Value.ACTIVE if toggle else Value.INACTIVE)

def watchLineState() -> None:
    global LAST_STATE_CHANGE
    # Assume a button connecting the pin to ground,
    # so pull it up and provide some debounce.
    with gpiod.request_lines(
        CHIP_PATH,
        consumer="watch-line-value",
        config={
            INPUT_BLUE: gpiod.LineSettings(
                edge_detection=Edge.BOTH,
                bias=Bias.PULL_UP,
                debounce_period=timedelta(milliseconds=10),
            ),
            INPUT_RED: gpiod.LineSettings(
                edge_detection=Edge.BOTH,
                bias=Bias.PULL_UP,
                debounce_period=timedelta(milliseconds=10),
            ),
            INPUT_GREEN: gpiod.LineSettings(
                edge_detection=Edge.BOTH,
                bias=Bias.PULL_UP,
                debounce_period=timedelta(milliseconds=10),
            )
        },
    ) as request:
        # Blocks until at least one event is available
        for event in request.read_edge_events():
            arr = state[event.line_offset]
            LAST_STATE_CHANGE = time.time()
            if (event.event_type is event.Type.FALLING_EDGE):
                arr.append([time.time()])
            elif (event.event_type is event.Type.RISING_EDGE):
                arr[-1].append(time.time())

def writeButtonPressLEDValue():
    for (pin, arr) in state.items():
        if (len(arr) == 0):
            continue
        ledBlink(io_map[pin], len(arr[-1]) == 1)


def watchRuntimeState():
    global state, recording
    if (time.time() - LAST_STATE_CHANGE) > 60 * 30:
        state = {
            INPUT_GREEN: [],
            INPUT_BLUE: [],
            INPUT_RED: []
        }
        if (recording):
            stopRecording()
            recording = False
            return

    if len(state[INPUT_BLUE]) > 0 and len(state[INPUT_GREEN]) > 0 and len(state[INPUT_RED]) > 0:
        lpBlue = state[INPUT_BLUE][-1]
        lpGreen = state[INPUT_GREEN][-1]
        lpRed = state[INPUT_RED][-1]

        if (len(lpBlue) != 2 or len(lpGreen) != 2 or len(lpRed) != 2):
            return
        else:
            ret = True
            ret &= lpGreen[0] < lpRed[0]
            ret &= lpRed[0] < lpBlue[0]

            ret &= lpBlue[1] < lpRed[1]
            ret &= lpRed[1] < lpGreen[1]

            if (ret):
                if (recording):
                    stopRecording()
                    recording = False
                else:
                    startRecording()
                    recording = True
        


wt = .25

ledBlink(LED_RED, True)
time.sleep(wt)
ledBlink(LED_BLUE, True)
time.sleep(wt)
ledBlink(LED_GREEN, True)
time.sleep(wt)
ledBlink(LED_RED, False)
time.sleep(wt)
ledBlink(LED_BLUE, False)
time.sleep(wt)
ledBlink(LED_GREEN, False)
time.sleep(wt)

while (True):
    watchLineState()
    writeButtonPressLEDValue()
    watchRuntimeState()




# while (True):
#     get_line_value(INPUT_BLUE)
    # if (get_line_value(INPUT_BLUE)):
    #     ledBlink(INPUT_BLUE)    
    # if (get_line_value(INPUT_RED)):
    #     ledBlink(INPUT_RED)    
    # if (get_line_value(INPUT_GREEN)):
    #     ledBlink(INPUT_GREEN)    