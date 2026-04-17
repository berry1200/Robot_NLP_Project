class SlotExtractor:
    """
    Simple Rule-Based Slot Extractor
    Extracts:
    - location
    - object
    """

    def __init__(self):
        self.known_locations = [
            "kitchen",
            "hallway",
            "window",
            "desk",
            "office",
            "living room"
        ]

        self.known_objects = [
            "cup",
            "bottle",
            "book",
            "ball",
            "phone"
        ]

    def extract_slots(self, sentence):
        sentence = sentence.lower()

        location = None
        obj = None

        # Check location
        for loc in self.known_locations:
            if loc in sentence:
                location = loc
                break

        # Check object
        for item in self.known_objects:
            if item in sentence:
                obj = item
                break

        return {
            "location": location,
            "object": obj
        }
