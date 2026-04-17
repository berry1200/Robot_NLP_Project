from transformers import pipeline

class EntityExtractor:
    """
    Transformer-based Named Entity Recognition
    """

    def __init__(self):
        self.ner_pipeline = pipeline(
            "ner",
            model="dslim/bert-base-NER",
            aggregation_strategy="simple"
        )

    def extract_entities(self, text):

        results = self.ner_pipeline(text)

        entities = []

        for entity in results:
            entities.append({
                "text": entity["word"],
                "label": entity["entity_group"]
            })

        return entities
