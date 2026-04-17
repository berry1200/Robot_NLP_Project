import csv
import os
from datetime import datetime


class InteractionLogger:
    """
    Phase A7 – Logging & Evaluation Module

    Logs every interaction for:
    - Safety analysis
    - ASR reliability study
    - Clarification rate tracking
    - Execution success rate
    """

    def __init__(self, log_file="interaction_logs.csv"):
        self.log_file = log_file
        self._initialize_log()

    # -------------------------------------------------
    # Create file if not exists
    # -------------------------------------------------
    def _initialize_log(self):

        if not os.path.exists(self.log_file):

            with open(self.log_file, mode="w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)

                writer.writerow([
                    "timestamp",
                    "transcription",
                    "interaction_type",      # NEW
                    "asr_confidence",
                    "intent",
                    "intent_confidence",
                    "final_confidence",
                    "safety_decision",
                    "slots",
                    "executed"
                ])

    # -------------------------------------------------
    # Log Interaction
    # -------------------------------------------------
    def log_interaction(
        self,
        transcription,
        asr_confidence,
        intent,
        intent_confidence,
        final_confidence,
        safety_decision,
        slots,
        executed
    ):

        # --------------------------------------------
        # Determine interaction type (NEW)
        # --------------------------------------------
        interaction_type = "NORMAL"

        if safety_decision == "ASR_REJECT":
            interaction_type = "ASR_REJECT"

        elif intent == "PENDING_CONTINUATION":
            interaction_type = "CONTINUATION"

        # --------------------------------------------
        # Write log
        # --------------------------------------------
        with open(self.log_file, mode="a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)

            writer.writerow([
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                transcription,
                interaction_type,
                round(asr_confidence, 4) if asr_confidence is not None else None,
                intent,
                round(intent_confidence, 4) if intent_confidence is not None else None,
                round(final_confidence, 4) if final_confidence is not None else None,
                safety_decision,
                str(slots),
                1 if executed else 0
            ])