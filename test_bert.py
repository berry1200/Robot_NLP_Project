from core.nlu.bert_intent_classifier import BERTIntentClassifier

classifier = BERTIntentClassifier(r"C:\Cmet Semester 2\Robot_NLP_Project\data\dataset_v2.csv") # update path of dataset 
classifier.load_model()

print("\n=== Testing Trained BERT Model ===\n")

while True:
    text = input("User: ")

    if text.lower() == "exit":
        break

    intent, confidence = classifier.predict(text)

    print(f"Predicted Intent: {intent}")
    print(f"Confidence: {round(confidence, 4)}\n")
