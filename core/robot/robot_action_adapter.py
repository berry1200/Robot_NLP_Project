class RobotActionAdapter:
    """
    Phase A9 - Robot Action Adapter
    ----------------------------------
    Converts high-level intents into robot action commands.
    This layer separates AI reasoning from robot hardware control.

    Fixes applied:
    - MOVE intent added (was missing - critical fix)
    - STOP intent added (was missing - critical fix)
    - GOODBYE intent added
    - HELP intent added
    - CANCEL intent added
    """

    def __init__(self):
        pass

    def execute_action(self, intent, slots):
        """
        Convert intent + slots into a robot command dictionary.
        Returns a command dict to be sent via NAOSocketClient.
        """

        # --------------------------------------------------
        # NAVIGATION
        # --------------------------------------------------
        if intent == "MOVE":
            location = slots.get("location")
            if location:
                return {"action": "MOVE", "location": location}
            else:
                return {"action": "MOVE", "location": None}

        # --------------------------------------------------
        # STOP
        # --------------------------------------------------
        elif intent == "STOP":
            return {"action": "STOP"}

        # --------------------------------------------------
        # OBJECT MANIPULATION
        # --------------------------------------------------
        elif intent == "PICK":
            obj = slots.get("object")
            return {"action": "PICK", "object": obj}

        elif intent == "PLACE":
            obj = slots.get("object")
            location = slots.get("location")
            return {"action": "PLACE", "object": obj, "location": location}

        # --------------------------------------------------
        # GESTURES / PERFORMANCE
        # --------------------------------------------------
        elif intent == "DANCE":
            return {"action": "DANCE"}

        elif intent == "REST":
            return {"action": "REST"}

        elif intent == "PLAY_MUSIC":
            return {"action": "PLAY_MUSIC"}

        # --------------------------------------------------
        # SOCIAL INTERACTION
        # --------------------------------------------------
        elif intent == "GREET":
            return {"action": "SAY", "text": "Hello! How can I assist you?"}

        elif intent == "GOODBYE":
            return {"action": "SAY", "text": "Goodbye! Have a great day."}

        elif intent == "HELP":
            return {
                "action": "SAY",
                "text": "I can help you. You can ask me to move, pick objects, dance, or rest."
            }

        elif intent == "CANCEL":
            return {"action": "SAY", "text": "Action cancelled."}

        # --------------------------------------------------
        # UNKNOWN / FALLBACK
        # --------------------------------------------------
        else:
            return {"action": "NONE"}