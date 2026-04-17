import pandas as pd


class MetricsEngine:
    """
    Phase A7 – Metrics Engine

    Reads interaction_logs.csv
    and computes evaluation statistics.
    """

    def __init__(self, log_file="interaction_logs.csv"):
        self.log_file = log_file
        self.df = pd.read_csv(self.log_file)

    # -------------------------------------------------
    # Core Metrics
    # -------------------------------------------------
    def compute_metrics(self):

        total = len(self.df)

        if total == 0:
            print("No interactions logged.")
            return

        # Basic counts
        asr_reject = len(self.df[self.df["interaction_type"] == "ASR_REJECT"])
        continuation = len(self.df[self.df["interaction_type"] == "CONTINUATION"])
        executed = len(self.df[self.df["executed"] == 1])
        clarify = len(self.df[self.df["safety_decision"] == "CLARIFY"])
        confirm = len(self.df[self.df["safety_decision"] == "CONFIRM"])
        repeat = len(self.df[self.df["safety_decision"] == "REPEAT"])

        # Means (ignore NaN automatically)
        mean_asr = self.df["asr_confidence"].mean()
        mean_intent = self.df["intent_confidence"].mean()
        mean_final = self.df["final_confidence"].mean()

        # Safety reliability score (safe execution ratio)
        safe_executions = len(
            self.df[
                (self.df["executed"] == 1) &
                (self.df["interaction_type"] == "NORMAL")
            ]
        )

        safety_score = (safe_executions / total) * 100

        # -------------------------------------------------
        # Print Results
        # -------------------------------------------------
        print("\n========== SYSTEM EVALUATION REPORT ==========\n")

        print(f"Total Interactions: {total}")
        print(f"ASR Rejection Rate: {(asr_reject/total)*100:.2f}%")
        print(f"Continuation Rate: {(continuation/total)*100:.2f}%")
        print(f"Execution Rate: {(executed/total)*100:.2f}%")
        print(f"Clarification Rate: {(clarify/total)*100:.2f}%")
        print(f"Confirmation Rate: {(confirm/total)*100:.2f}%")
        print(f"Repeat Rate: {(repeat/total)*100:.2f}%")

        print("\n---- Confidence Statistics ----")
        print(f"Mean ASR Confidence: {mean_asr:.4f}")
        print(f"Mean Intent Confidence: {mean_intent:.4f}")
        print(f"Mean Final Confidence: {mean_final:.4f}")

        print("\n---- Safety Reliability ----")
        print(f"Safety Reliability Score: {safety_score:.2f}%")

        print("\n==============================================\n")