import torch
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from transformers import (
    BertTokenizer,
    BertForSequenceClassification,
    Trainer,
    TrainingArguments
)
from datasets import Dataset


class BERTIntentClassifier:

    def __init__(self, dataset_path):
        self.dataset_path = dataset_path
        self.model_name = "bert-base-uncased"
        self.tokenizer = BertTokenizer.from_pretrained(self.model_name)
        self.label_encoder = LabelEncoder()
        self.model = None

    def load_and_prepare_data(self):
        df = pd.read_csv(self.dataset_path)

        texts = df["sentence"].tolist()
        labels = self.label_encoder.fit_transform(df["label"])

        X_train, X_val, y_train, y_val = train_test_split(
            texts,
            labels,
            test_size=0.2,
            stratify=labels,
            random_state=42
        )

        train_dataset = Dataset.from_dict({
            "text": X_train,
            "label": y_train
        })

        val_dataset = Dataset.from_dict({
            "text": X_val,
            "label": y_val
        })

        return train_dataset, val_dataset

    def tokenize_function(self, examples):
        return self.tokenizer(
            examples["text"],
            padding="max_length",
            truncation=True,
            max_length=32
        )

    def train(self):
        train_dataset, val_dataset = self.load_and_prepare_data()

        train_dataset = train_dataset.map(self.tokenize_function, batched=True)
        val_dataset = val_dataset.map(self.tokenize_function, batched=True)

        train_dataset.set_format(type="torch", columns=["input_ids", "attention_mask", "label"])
        val_dataset.set_format(type="torch", columns=["input_ids", "attention_mask", "label"])

        num_labels = len(self.label_encoder.classes_)

        self.model = BertForSequenceClassification.from_pretrained(
            self.model_name,
            num_labels=num_labels
        )

        training_args = TrainingArguments(
            output_dir="./bert_results",
            per_device_train_batch_size=16,
            per_device_eval_batch_size=16,
            num_train_epochs=16,
            weight_decay=0.01,
            logging_dir="./bert_logs",
            save_strategy="epoch",
            report_to="none"
        )

        trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=val_dataset,
        )

        trainer.train()

        # Save model + tokenizer
        self.model.save_pretrained("./bert_model")
        self.tokenizer.save_pretrained("./bert_model")

        # ✅ Save label encoder
        joblib.dump(self.label_encoder, "./bert_model/label_encoder.pkl")

        print("✅ BERT training complete and model saved.")

    def load_model(self):
        self.model = BertForSequenceClassification.from_pretrained("./bert_model")
        self.tokenizer = BertTokenizer.from_pretrained("./bert_model")

        # ✅ Load label encoder
        self.label_encoder = joblib.load("./bert_model/label_encoder.pkl")

    def predict(self, text):
        self.model.eval()

        device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model.to(device)

        inputs = self.tokenizer(
            text,
            return_tensors="pt",
            truncation=True,
            padding=True,
            max_length=32
        ).to(device)

        with torch.no_grad():
            outputs = self.model(**inputs)

        probs = torch.nn.functional.softmax(outputs.logits, dim=1)
        confidence = torch.max(probs).item()
        predicted_class = torch.argmax(probs).item()

        intent = self.label_encoder.inverse_transform([predicted_class])[0]

        return intent, confidence
