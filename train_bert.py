from core.nlu.bert_intent_classifier import BERTIntentClassifier

classifier = BERTIntentClassifier(r"C:\Cmet Semester 2\Robot_NLP_Project\data\dataset_v2.csv")  # add dataset path here depending on where you put it
classifier.train()
