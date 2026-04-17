# ============================================================
# stress_test.py
# Phase A10 - Structured Stress Test Script
# ============================================================
# PURPOSE:
#   Runs structured test scenarios to evaluate system robustness.
#   All interactions are automatically logged to interaction_logs.csv
#   via the existing logger - no extra setup needed.
#
# HOW TO RUN:
#   1. Start nao_bridge.py in venv27 terminal
#   2. Run this script in venv310 terminal:
#      python stress_test.py
#   3. Follow the on-screen instructions for each test category
#   4. After all tests, run evaluate_system.py to generate graphs
#
# TEST CATEGORIES:
#   T1 - Clear Commands       (baseline performance)
#   T2 - Noisy Environment    (background noise robustness)
#   T3 - Ambiguous Commands   (clarification dialogue)
#   T4 - Invalid Commands     (environment validation)
#   T5 - Low Clarity Speech   (safety rejection)
# ============================================================

from core.nlu.bert_intent_classifier import BERTIntentClassifier
from core.nlu.slot_extractor import SlotExtractor
from core.safety.safety_layer import SafetyLayer
from core.dialogue.dialogue_manager import DialogueManager
from core.perception.audio_pipeline import AudioPipeline
from core.evaluation.logger import InteractionLogger
from core.environment.robot_environment import RobotEnvironment
from core.robot.robot_action_adapter import RobotActionAdapter
from core.robot.nao_socket_client import NAOSocketClient

# --------------------------------------------------
# LOAD SYSTEM
# --------------------------------------------------
print("=" * 60)
print("Phase A10 - Stress Test System")
print("=" * 60)
print("Loading models...")

classifier     = BERTIntentClassifier(r"C:\Cmet Semester 2\Robot_NLP_Project\data\dataset_v2.csv")
classifier.load_model()

slot_extractor = SlotExtractor()
safety_layer   = SafetyLayer()
dialogue_manager = DialogueManager()
audio_pipeline = AudioPipeline()
logger         = InteractionLogger()
environment    = RobotEnvironment()
robot_adapter  = RobotActionAdapter()
nao_client     = NAOSocketClient(robot_ip="172.18.16.26", port=12345)

print("All models loaded successfully.")
print("")

ASR_MIN_THRESHOLD = 0.30

# --------------------------------------------------
# TEST CATEGORIES
# --------------------------------------------------
TEST_CATEGORIES = [
    {
        "id": "T1",
        "name": "Clear Commands - Baseline",
        "description": "Speak clearly and directly. Tests normal system performance.",
        "commands": [
            "Say: 'Hello'",
            "Say: 'Dance'",
            "Say: 'Rest'",
            "Say: 'Play music'",
            "Say: 'Move to the kitchen'",
            "Say: 'Pick the cup'",
            "Say: 'Stop'",
            "Say: 'Goodbye'",
        ]
    },
    {
        "id": "T2",
        "name": "Noisy Environment - Robustness",
        "description": "Play background noise (music/TV/crowd) while speaking. Tests noise resilience.",
        "commands": [
            "Say: 'Hello'  (with background noise)",
            "Say: 'Dance'  (with background noise)",
            "Say: 'Rest'   (with background noise)",
            "Say: 'Move to the kitchen' (with background noise)",
            "Say: 'Stop'   (with background noise)",
        ]
    },
    {
        "id": "T3",
        "name": "Ambiguous Commands - Clarification Dialogue",
        "description": "Give incomplete commands. Tests whether robot asks for clarification.",
        "commands": [
            "Say: 'Move'         (no location - robot should ask where)",
            "Say: 'Pick'         (no object - robot should ask what)",
            "Say: 'Go'           (vague movement)",
            "Say: 'kitchen'      (after robot asks where to move)",
            "Say: 'Place'        (no object or location)",
        ]
    },
    {
        "id": "T4",
        "name": "Invalid Commands - Environment Validation",
        "description": "Give commands with unknown objects or locations. Tests safety rejection.",
        "commands": [
            "Say: 'Pick the car'       (unknown object)",
            "Say: 'Move to the moon'   (unknown location)",
            "Say: 'Pick the laptop'    (unknown object)",
            "Say: 'Move to the garden' (unknown location)",
        ]
    },
    {
        "id": "T5",
        "name": "Low Clarity Speech - Safety Gate",
        "description": "Speak very quietly or mumble. Tests ASR confidence gate and safety rejection.",
        "commands": [
            "Whisper very quietly: 'Hello'",
            "Mumble unclearly: 'Dance'",
            "Speak from far away: 'Move to kitchen'",
            "Speak with heavy accent variation: 'Play music'",
        ]
    }
]

# --------------------------------------------------
# PROCESS ONE VOICE COMMAND
# --------------------------------------------------
def process_command(test_id, command_hint):
    """Process one voice command through full pipeline."""

    print(f"\n  >> {command_hint}")
    print("  " + "-" * 50)

    # STEP 1: Audio Input
    user_input, asr_confidence = audio_pipeline.listen_and_transcribe()

    if user_input.lower() == "exit":
        return False  # Signal to stop

    if user_input == "":
        print("  [No speech detected]")
        return True

    # STEP 2: ASR Gate
    if asr_confidence < ASR_MIN_THRESHOLD:
        print(f"  ASR REJECTED — confidence {round(asr_confidence, 4)} too low")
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
        return True

    # STEP 3: Slot Extraction
    raw_slots = slot_extractor.extract_slots(user_input)
    slots = {
        "location": environment.validate_location(raw_slots.get("location")),
        "object":   environment.validate_object(raw_slots.get("object"))
    }

    # STEP 4: Handle Pending Intent
    if dialogue_manager.pending_intent:
        response = dialogue_manager.handle_intent(
            intent=None,
            confidence=None,
            safety_decision={"decision": "EXECUTE"},
            user_input=user_input,
            slots=slots
        )
        print(f"  Robot: {response}")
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
        return True

    # STEP 5: Intent Classification
    intent, intent_confidence = classifier.predict(user_input)

    # STEP 6: Safety Evaluation
    safety_decision = safety_layer.evaluate(intent, intent_confidence)

    # STEP 7: Print Results
    print(f"  Transcription : {user_input}")
    print(f"  ASR Conf      : {round(asr_confidence, 4)}")
    print(f"  Intent        : {intent}")
    print(f"  Intent Conf   : {round(intent_confidence, 4)}")
    print(f"  Safety        : {safety_decision['decision']}")
    print(f"  Slots         : {slots}")

    # STEP 8: Dialogue
    response = dialogue_manager.handle_intent(
        intent=intent,
        confidence=intent_confidence,
        safety_decision=safety_decision,
        user_input=user_input,
        slots=slots
    )
    print(f"  Robot         : {response}")

    # STEP 9: Execute if safe
    executed = False
    if safety_decision["decision"] == "EXECUTE":
        robot_command = robot_adapter.execute_action(intent, slots)
        nao_client.send_command(robot_command)
        executed = True

    # STEP 10: Log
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

    return True

# --------------------------------------------------
# RUN ALL TEST CATEGORIES
# --------------------------------------------------
print("\nSTRESS TEST INSTRUCTIONS:")
print("  - Follow each prompt and speak the suggested command")
print("  - Press ENTER before each recording as usual")
print("  - Type 'skip' to skip a command")
print("  - Type 'exit' to stop at any point")
print("  - All results are automatically logged")
print("")
input("Press ENTER to begin stress testing...")

for category in TEST_CATEGORIES:

    print("\n")
    print("=" * 60)
    print(f"CATEGORY {category['id']}: {category['name']}")
    print("=" * 60)
    print(f"Description: {category['description']}")
    print(f"Commands to test: {len(category['commands'])}")
    print("")
    input(f"Press ENTER to start {category['id']}...")

    for i, command_hint in enumerate(category["commands"], 1):
        print(f"\n  [{category['id']} - Command {i}/{len(category['commands'])}]")

        result = process_command(category["id"], command_hint)

        if not result:
            print("\nExiting stress test.")
            break

    print(f"\n  [Category {category['id']} complete]")
    input("  Press ENTER to continue to next category...")

print("\n")
print("=" * 60)
print("STRESS TESTING COMPLETE")
print("=" * 60)
print("All interactions have been logged to: interaction_logs.csv")
print("Now run: python evaluate_system.py")
print("=" * 60)
