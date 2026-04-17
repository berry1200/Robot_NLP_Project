from core.nlu.bert_intent_classifier import BERTIntentClassifier
from core.nlu.slot_extractor import SlotExtractor
from core.safety.safety_layer import SafetyLayer
from core.dialogue.dialogue_manager import DialogueManager
from core.perception.audio_pipeline import AudioPipeline
from core.evaluation.logger import InteractionLogger
from core.environment.robot_environment import RobotEnvironment
from core.robot.robot_action_adapter import RobotActionAdapter
from core.robot.nao_socket_client import NAOSocketClient   # UPDATED

print("Loading BERT model...")
classifier = BERTIntentClassifier(r"C:\Cmet Semester 2\Robot_NLP_Project\data\dataset_v2.csv") # update path of dataset if needed
classifier.load_model()
print("✅ BERT model loaded successfully.")

slot_extractor = SlotExtractor()
safety_layer = SafetyLayer()
dialogue_manager = DialogueManager()
audio_pipeline = AudioPipeline()

# Initialize Logger
logger = InteractionLogger()

# Initialize Environment
environment = RobotEnvironment()

# Initialize Robot Action Adapter
robot_adapter = RobotActionAdapter()

# NEW: Initialize NAO Socket Client
# Use robot_ip="127.0.0.1"   for Choregraphe virtual robot
# Use robot_ip="172.18.16.26" for real NAO (connect to laptop bridge)
nao_client = NAOSocketClient(robot_ip="127.0.0.1", port=12345)

print("\n=== Final Deployment Model (Voice + BERT + Safety) ===")
print("Say 'exit' to quit.\n")

# ------------------------------
# ASR RELIABILITY THRESHOLD
# ------------------------------
ASR_MIN_THRESHOLD = 0.30

while True:

    # --------------------------------------
    # STEP 1: AUDIO INPUT
    # --------------------------------------
    user_input, asr_confidence = audio_pipeline.listen_and_transcribe()

    if user_input.lower() == "exit":
        print("Robot: Goodbye.")
        break

    if user_input == "":
        continue

    # --------------------------------------
    # STEP 2: ASR GATE
    # --------------------------------------
    if asr_confidence < ASR_MIN_THRESHOLD:
        print("\n⚠ ASR confidence too low.")
        print("Robot: I could not hear clearly. Please repeat.")

        logger.log_interaction(
            transcription=user_input,
            asr_confidence=asr_confidence,
            intent=None,
            intent_confidence=None,
            final_confidence=None,
            safety_decision="ASR_REJECT",
            slots=None,
            executed=False
        )

        continue

    # --------------------------------------
    # STEP 3: SLOT EXTRACTION
    # --------------------------------------
    raw_slots = slot_extractor.extract_slots(user_input)

    slots = {
        "location": environment.validate_location(raw_slots.get("location")),
        "object": environment.validate_object(raw_slots.get("object"))
    }

    # --------------------------------------
    # STEP 4: HANDLE PENDING INTENT
    # --------------------------------------
    if dialogue_manager.pending_intent:

        response = dialogue_manager.handle_intent(
            intent=None,
            confidence=None,
            safety_decision={"decision": "EXECUTE"},
            user_input=user_input,
            slots=slots
        )

        print("Robot:", response)

        logger.log_interaction(
            transcription=user_input,
            asr_confidence=asr_confidence,
            intent="PENDING_CONTINUATION",
            intent_confidence=None,
            final_confidence=None,
            safety_decision="EXECUTE",
            slots=slots,
            executed=True
        )

        continue

    # --------------------------------------
    # STEP 5: INTENT CLASSIFICATION
    # --------------------------------------
    intent, intent_confidence = classifier.predict(user_input)

    # --------------------------------------
    # STEP 6: SAFETY EVALUATION
    # --------------------------------------
    safety_decision = safety_layer.evaluate(intent, intent_confidence)

    print("\nIntent:", intent)
    print("Intent Confidence:", round(intent_confidence, 4))
    print("ASR Confidence:", round(asr_confidence, 4))
    print("Validated Slots:", slots)
    print("Safety Decision:", safety_decision["decision"])

    # --------------------------------------
    # STEP 7: DIALOGUE HANDLING
    # --------------------------------------
    response = dialogue_manager.handle_intent(
        intent=intent,
        confidence=intent_confidence,
        safety_decision=safety_decision,
        user_input=user_input,
        slots=slots
    )

    print("Robot:", response)

    # --------------------------------------
    # STEP 8: ROBOT ACTION ADAPTER
    # --------------------------------------
    if safety_decision["decision"] == "EXECUTE":

        robot_command = robot_adapter.execute_action(intent, slots)

        print("Robot Command:", robot_command)

        # Send command to NAO via socket bridge
        nao_client.send_command(robot_command)

    # --------------------------------------
    # STEP 9: LOG INTERACTION
    # --------------------------------------
    executed = safety_decision["decision"] == "EXECUTE"

    logger.log_interaction(
        transcription=user_input,
        asr_confidence=asr_confidence,
        intent=intent,
        intent_confidence=intent_confidence,
        final_confidence=intent_confidence,
        safety_decision=safety_decision["decision"],
        slots=slots,
        executed=executed
    )