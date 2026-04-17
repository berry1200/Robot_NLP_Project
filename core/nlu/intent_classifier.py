import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression


class IntentClassifier:
    """
    This class handles:
    - Loading dataset
    - Training model
    - Predicting intent
    - Returning confidence score
    """

    def __init__(self, dataset_path):
        self.dataset_path = dataset_path
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2))
        self.model = LogisticRegression(max_iter=1000)

    def train(self):
        """
        Loads dataset and trains the model.
        """
        df = pd.read_csv(self.dataset_path)

        X = df["sentence"]
        y = df["label"]

        X_tfidf = self.vectorizer.fit_transform(X)
        self.model.fit(X_tfidf, y)

        print("✅ Intent model trained successfully.")

    def predict(self, text):
        """
        Predicts intent and confidence score.
        """
        X_input = self.vectorizer.transform([text])
        probabilities = self.model.predict_proba(X_input)[0]

        confidence = probabilities.max()
        intent = self.model.classes_[probabilities.argmax()]

        return intent, confidence
