from naoqi import ALProxy


class NAOController:
    """
    Phase A9.2 – NAO Robot Controller

    Responsible for sending commands to the real NAO robot.
    Converts high-level robot commands into NAOqi API calls.
    """

    def __init__(self, robot_ip="127.0.0.1", port=9559):

        print("Connecting to NAO robot...")

        self.robot_ip = robot_ip
        self.port = port

        try:
            self.tts = ALProxy("ALTextToSpeech", robot_ip, port)
            self.motion = ALProxy("ALMotion", robot_ip, port)
            self.posture = ALProxy("ALRobotPosture", robot_ip, port)
            self.behavior = ALProxy("ALBehaviorManager", robot_ip, port)

            print("✅ Connected to NAO successfully.")

        except Exception as e:
            print("❌ Failed to connect to NAO:", e)

    # --------------------------------------------------
    # MAIN EXECUTION ENTRY
    # --------------------------------------------------

    def execute(self, command):

        action = command.get("action")

        if action == "SAY":

            text = command.get("text", "Hello")
            self.say(text)

        elif action == "DANCE":

            self.dance()

        elif action == "REST":

            self.rest()

        elif action == "PLAY_MUSIC":

            self.play_music()

        elif action == "PICK":

            obj = command.get("object")
            self.pick(obj)

        elif action == "PLACE":

            obj = command.get("object")
            location = command.get("location")
            self.place(obj, location)

    # --------------------------------------------------
    # ACTION IMPLEMENTATIONS
    # --------------------------------------------------

    def say(self, text):

        print("NAO speaking:", text)
        self.tts.say(text)

    def dance(self):

        print("NAO performing dance gesture")

        try:
            if self.behavior.isBehaviorInstalled("animations/Stand/Gestures/Hey_1"):
                self.behavior.runBehavior("animations/Stand/Gestures/Hey_1")
        except:
            print("Dance behavior not found")

    def rest(self):

        print("NAO going to rest posture")

        try:
            self.posture.goToPosture("Sit", 0.5)
        except:
            print("Posture command failed")

    def play_music(self):

        print("NAO pretending to play music")
        self.tts.say("Playing music")

    def pick(self, obj):

        print("NAO simulating pick action")

        self.tts.say("Picking the " + str(obj))

    def place(self, obj, location):

        print("NAO simulating place action")

        self.tts.say("Placing the " + str(obj) + " on the " + str(location))