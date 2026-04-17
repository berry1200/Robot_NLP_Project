from core.nlu.entity_extractor import EntityExtractor

extractor = EntityExtractor()

sentences = [
    "move to the kitchen",
    "collect the cup",
    "place the bottle on the desk",
    "go to London"
]

for s in sentences:
    print("\nSentence:", s)
    print("Entities:", extractor.extract_entities(s))
