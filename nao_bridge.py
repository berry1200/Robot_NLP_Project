# -*- coding: utf-8 -*-
# ============================================================
# NAO Bridge - Python 2.7
# ============================================================
# Receives commands from AI system (Python 3.10) via TCP socket
# Executes commands on NAO V6 robot via NAOqi SDK
#
# USAGE MODES:
#   Choregraphe Simulator : ROBOT_IP = "127.0.0.1"
#   Real NAO Robot        : ROBOT_IP = "172.18.16..." change depends on your network setup
#
# HOW TO USE WITH CHOREGRAPHE:
#   1. Open Choregraphe
#   2. Click Connection menu -> Connect to Virtual Robot
#   3. Virtual NAO appears in the 3D viewer
#   4. Run this script in venv27
#   5. Run main.py or test_bridge.py in venv310
# ============================================================

import socket
import json

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------
# Set to "127.0.0.1" for Choregraphe virtual robot
# Set to "172.18.16..." for real NAO robot
ROBOT_IP   = "127.0.0.1"
NAOQI_PORT = 12425 #9559 is default NAOqi port for both real and virtual robots

# Socket server settings
# HOST = "" means listen on all interfaces so NAO can reach laptop
HOST        = ""
SOCKET_PORT = 12345

# --------------------------------------------------
# INITIALISE NAOqi PROXIES
# --------------------------------------------------
print("=" * 50)
print("NAO Bridge - Python 2.7")
print("Connecting to NAO at", ROBOT_IP, "port", NAOQI_PORT)
print("=" * 50)

try:
    from naoqi import ALProxy

    tts      = ALProxy("ALTextToSpeech",    ROBOT_IP, NAOQI_PORT)
    motion   = ALProxy("ALMotion",          ROBOT_IP, NAOQI_PORT)
    posture  = ALProxy("ALRobotPosture",    ROBOT_IP, NAOQI_PORT)
    behavior = ALProxy("ALBehaviorManager", ROBOT_IP, NAOQI_PORT)

    print("Connected successfully.")
    if ROBOT_IP == "127.0.0.1":
        print("Mode: CHOREGRAPHE SIMULATOR")
    else:
        print("Mode: REAL ROBOT")

except Exception as e:
    print("ERROR: Could not connect to NAO:", e)
    print("")
    print("Checklist:")
    print("  - Is Choregraphe open with Virtual Robot connected?")
    print("  - Or is real NAO powered on?")
    print("  - Is ROBOT_IP correct?")
    raise SystemExit(1)

# --------------------------------------------------
# HELPER: Ensure robot is standing before motion
# --------------------------------------------------
def ensure_standing():
    try:
        motion.wakeUp()
        posture.goToPosture("Stand", 0.5)
    except Exception as e:
        print("Warning: Could not ensure standing posture:", e)

# --------------------------------------------------
# HELPER: Enable body stiffness
# --------------------------------------------------
def enable_stiffness():
    try:
        motion.setStiffnesses("Body", 1.0)
    except Exception as e:
        print("Warning: Could not set stiffness:", e)

# --------------------------------------------------
# START SOCKET SERVER
# --------------------------------------------------
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind((HOST, SOCKET_PORT))
server.listen(5)

print("")
print("Bridge ready. Listening on port", SOCKET_PORT)
print("Waiting for commands from AI system...")
print("")

# --------------------------------------------------
# MAIN COMMAND LOOP
# --------------------------------------------------
while True:

    client, addr = server.accept()
    print(">> Command received from:", addr)

    data = client.recv(4096)
    ack  = "OK"

    try:
        command = json.loads(data)
        action  = command.get("action")

        print("   Action  :", action)
        print("   Command :", command)

        # ----------------------------------------
        # SAY
        # ----------------------------------------
        if action == "SAY":
            text = command.get("text", "Hello")
            tts.say(str(text))

        # ----------------------------------------
        # MOVE
        # ----------------------------------------
        elif action == "MOVE":
            location = command.get("location")
            enable_stiffness()
            ensure_standing()
            if location:
                tts.say("Moving to the " + str(location))
            else:
                tts.say("Moving now")
            motion.moveTo(0.5, 0, 0)

        # ----------------------------------------
        # STOP
        # ----------------------------------------
        elif action == "STOP":
            motion.stopMove()
            tts.say("Stopping now")

        # ----------------------------------------
        # DANCE
        # ----------------------------------------
        elif action == "DANCE":
            enable_stiffness()
            ensure_standing()

            # Disco is NAO's built-in dance behavior - listed first
            dance_behaviors = [
                "animations/Stand/Dances/Disco_1",
                "animations/Stand/Dances/Disco_2",
                "animations/Stand/Dances/Disco_3",
                "animations/Stand/Dances/Disco_4",
                "animations/Stand/Gestures/Hey_1",
                "animations/Stand/Gestures/BowShort_1",
                "animations/Stand/Gestures/Enthusiastic_4",
                "animations/Stand/Gestures/Yes_1"
            ]

            executed = False
            for b in dance_behaviors:
                if behavior.isBehaviorInstalled(b):
                    print("   Running behavior:", b)
                    tts.say("Let me dance!")
                    behavior.runBehavior(b)
                    executed = True
                    break

            if not executed:
                tts.say("I am dancing!")
                motion.angleInterpolationWithSpeed(
                    ["LShoulderPitch", "RShoulderPitch"],
                    [-0.5, -0.5],
                    0.3
                )
                motion.angleInterpolationWithSpeed(
                    ["LShoulderPitch", "RShoulderPitch"],
                    [1.5, 1.5],
                    0.3
                )

        # ----------------------------------------
        # REST
        # ----------------------------------------
        elif action == "REST":
            enable_stiffness()
            tts.say("Resting now")
            posture.goToPosture("Crouch", 0.5)

        # ----------------------------------------
        # PLAY MUSIC
        # ----------------------------------------
        elif action == "PLAY_MUSIC":
            tts.say("Playing music now")
            tts.say("La la la la la la la")

        # ----------------------------------------
        # PICK
        # ----------------------------------------
        elif action == "PICK":
            obj = command.get("object")
            if obj:
                tts.say("Picking the " + str(obj))
            else:
                tts.say("Picking the object")

        # ----------------------------------------
        # PLACE
        # ----------------------------------------
        elif action == "PLACE":
            obj      = command.get("object")
            location = command.get("location")
            if obj and location:
                tts.say("Placing the " + str(obj) + " on the " + str(location))
            elif obj:
                tts.say("Placing the " + str(obj))
            else:
                tts.say("Placing the object")

        # ----------------------------------------
        # GOODBYE
        # ----------------------------------------
        elif action == "GOODBYE":
            tts.say("Goodbye! Have a great day.")

        # ----------------------------------------
        # NONE
        # ----------------------------------------
        elif action == "NONE":
            print("   No action required.")

        # ----------------------------------------
        # UNKNOWN
        # ----------------------------------------
        else:
            print("   Unknown action:", action)
            tts.say("I did not understand that command")
            ack = "UNKNOWN_ACTION"

    except ValueError as e:
        print("JSON parse error:", e)
        ack = "ERROR"

    except Exception as e:
        print("Command execution error:", e)
        ack = "ERROR"

    # Send acknowledgement back to AI system
    try:
        client.send(ack.encode("utf-8"))
        print("   ACK sent:", ack)
    except Exception as e:
        print("Failed to send ACK:", e)

    client.close()
    print("")