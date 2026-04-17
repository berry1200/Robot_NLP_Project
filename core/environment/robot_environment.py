class RobotEnvironment:
    """
    Environment Knowledge Base
    ----------------------------
    Defines known locations and objects available to the robot.
    Prevents execution of unknown or unsafe commands.
    """

    def __init__(self):

        # Known physical locations in environment
        self.known_locations = [
            "kitchen",
            "hallway",
            "shelf",
            "floor",
            "desk",
            "table",
            "window",
            "sofa",
            "office"
        ]

        # Known manipulatable objects
        self.known_objects = [
            "cup",
            "book",
            "box",
            "bottle",
            "remote",
            "phone"
        ]

    # --------------------------------------
    # Validate location
    # --------------------------------------
    def validate_location(self, location):
        if location is None:
            return None

        if location.lower() in self.known_locations:
            return location.lower()

        return None

    # --------------------------------------
    # Validate object
    # --------------------------------------
    def validate_object(self, obj):
        if obj is None:
            return None

        if obj.lower() in self.known_objects:
            return obj.lower()

        return None
