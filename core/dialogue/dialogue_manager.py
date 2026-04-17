class DialogueManager:

    def __init__(self):
        self.pending_intent = None
        self.pending_slots = {}

        self.task_intents = {
            "MOVE",
            "PICK",
            "PLACE",
            "STOP",
            "DANCE",
            "PLAY_MUSIC",
            "REST"
        }

    def handle_intent(self, intent, confidence, safety_decision, user_input, slots):

        decision = safety_decision["decision"]

        # ================= CONTEXT HANDLING =================
        if self.pending_intent:

            # Merge new slots with pending
            for key, value in slots.items():
                if value:
                    self.pending_slots[key] = value

            # Check if required slots now available
            if self.pending_intent == "MOVE" and self.pending_slots.get("location"):
                location = self.pending_slots["location"]
                self.reset_context()
                return f"Moving to {location}."

            if self.pending_intent == "PICK" and self.pending_slots.get("object"):
                obj = self.pending_slots["object"]
                self.reset_context()
                return f"Picking up the {obj}."

            if self.pending_intent == "PLACE" and \
               self.pending_slots.get("object") and \
               self.pending_slots.get("location"):

                obj = self.pending_slots["object"]
                location = self.pending_slots["location"]
                self.reset_context()
                return f"Placing the {obj} on the {location}."

            return "Please provide the missing information."

        # ================= EXECUTE =================
        if decision == "EXECUTE":

            if intent in self.task_intents:

                if intent == "MOVE":
                    if slots["location"]:
                        return f"Moving to {slots['location']}."
                    else:
                        self.pending_intent = "MOVE"
                        self.pending_slots = {}
                        return "Where should I move to?"

                if intent == "PICK":
                    if slots["object"]:
                        return f"Picking up the {slots['object']}."
                    else:
                        self.pending_intent = "PICK"
                        self.pending_slots = {}
                        return "What should I pick?"

                if intent == "PLACE":
                    if slots["object"] and slots["location"]:
                        return f"Placing the {slots['object']} on the {slots['location']}."
                    else:
                        self.pending_intent = "PLACE"
                        self.pending_slots = {}
                        return "Please specify object and location."

                return f"Executing action: {intent}"

            else:
                return self.handle_social(intent)

        elif decision == "CONFIRM":
            return f"I understood '{intent}'. Please confirm."

        elif decision == "CLARIFY":
            return "Could you please clarify your command?"

        else:
            return "I could not understand clearly. Please repeat your command."

    def handle_social(self, intent):

        if intent == "GREET":
            return "Hello. How can I assist you?"

        elif intent == "GOODBYE":
            return "Goodbye."

        elif intent == "HELP":
            return "How can I help you?"

        else:
            return "Okay."

    def reset_context(self):
        self.pending_intent = None
        self.pending_slots = {}
