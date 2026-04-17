class SafetyLayer:
    """
    Confidence-Based Safety Arbitrator
    Decides whether robot should:
    - Execute
    - Confirm
    - Clarify
    - Repeat

    Now supports optional ASR confidence integration.
    """

    def __init__(self):
        # Locked decision thresholds
        self.execute_threshold = 0.99
        self.confirm_threshold = 0.95
        self.clarify_threshold = 0.70

        # NEW: ASR minimum acceptable threshold
        self.asr_min_threshold = 0.50  # Below this → reject immediately

    def evaluate(self, intent, confidence, asr_confidence=None):
        """
        Returns decision dictionary

        Parameters:
        - intent: predicted intent label
        - confidence: intent model confidence
        - asr_confidence: optional speech recognition confidence
        """

        # -------------------------------
        # 1️⃣ If ASR confidence provided
        # -------------------------------
        if asr_confidence is not None:

            # If speech itself unreliable → reject immediately
            if asr_confidence < self.asr_min_threshold:
                return {
                    "decision": "REPEAT",
                    "intent": intent,
                    "reason": "LOW_ASR_CONFIDENCE"
                }

            # Combine ASR + Intent conservatively
            combined_confidence = min(confidence, asr_confidence)

        else:
            combined_confidence = confidence

        # -------------------------------
        # 2️⃣ Standard Strict Safety Logic
        # -------------------------------

        if combined_confidence >= self.execute_threshold:
            return {
                "decision": "EXECUTE",
                "intent": intent,
                "reason": "HIGH_CONFIDENCE"
            }

        elif combined_confidence >= self.confirm_threshold:
            return {
                "decision": "CONFIRM",
                "intent": intent,
                "reason": "MEDIUM_HIGH_CONFIDENCE"
            }

        elif combined_confidence >= self.clarify_threshold:
            return {
                "decision": "CLARIFY",
                "intent": intent,
                "reason": "MEDIUM_CONFIDENCE"
            }

        else:
            return {
                "decision": "REPEAT",
                "intent": intent,
                "reason": "LOW_CONFIDENCE"
            }
