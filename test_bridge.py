# ============================================================
# test_bridge.py
# Phase A9.3 - NAO Bridge Step-by-Step Test Script
# ============================================================
# PURPOSE:
#   Tests the full AI -> Socket -> NAO bridge pipeline
#   incrementally without needing voice input.
#
# HOW TO USE:
#   1. Start nao_bridge.py on the NAO machine (Python 2.7)
#   2. Run this script on the AI machine (Python 3.10)
#   3. Each test runs in sequence with a pause between them
#
# RUN:
#   python test_bridge.py
# ============================================================

import time
import sys
import socket
import json

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------
NAO_IP   = "127.0.0.1"
NAO_PORT = 12345
TIMEOUT         = 5   # seconds - default
TIMEOUT_SLOW    = 20  # seconds - for DANCE and MOVE (physical motions)

# --------------------------------------------------
# TEST RESULT TRACKING
# --------------------------------------------------
results = []

def report(test_name, passed, detail=""):
    status = "PASS" if passed else "FAIL"
    results.append((test_name, status, detail))
    symbol = "✅" if passed else "❌"
    print(f"{symbol} [{status}] {test_name}")
    if detail:
        print(f"       → {detail}")
    print()


# ==============================================================
# HELPER: Raw socket send + receive
# ==============================================================
def raw_send(command, label, timeout=None):
    """
    Low-level socket send without using NAOSocketClient class.
    Used for isolated connection tests.
    """
    if timeout is None:
        timeout = TIMEOUT
    try:
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.settimeout(timeout)
        client.connect((NAO_IP, NAO_PORT))

        message = json.dumps(command)
        client.send(message.encode("utf-8"))

        response = client.recv(1024).decode("utf-8")
        client.close()

        return response

    except socket.timeout:
        return "TIMEOUT"
    except ConnectionRefusedError:
        return "REFUSED"
    except Exception as e:
        return "ERROR: " + str(e)


# ==============================================================
# TEST 1 — Socket Connection Test
# ==============================================================
def test_1_connection():
    print("=" * 55)
    print("TEST 1: Socket Connection to NAO Bridge")
    print("=" * 55)
    print(f"Attempting to connect to {NAO_IP}:{NAO_PORT} ...")
    print()

    try:
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.settimeout(TIMEOUT)
        client.connect((NAO_IP, NAO_PORT))
        client.close()
        report("Socket Connection", True, f"Connected to {NAO_IP}:{NAO_PORT}")
        return True

    except socket.timeout:
        report("Socket Connection", False,
               "Timed out. Is nao_bridge.py running on NAO?")
        return False

    except ConnectionRefusedError:
        report("Socket Connection", False,
               "Connection refused. Start nao_bridge.py first.")
        return False

    except Exception as e:
        report("Socket Connection", False, str(e))
        return False


# ==============================================================
# TEST 2 — SAY Command (simplest NAO action)
# ==============================================================
def test_2_say():
    print("=" * 55)
    print("TEST 2: SAY Command")
    print("=" * 55)
    print("NAO should say: 'Bridge connection test successful'")
    print()

    command = {"action": "SAY", "text": "Bridge connection test successful"}
    response = raw_send(command, "SAY")

    passed = (response == "OK")
    report("SAY Command", passed, f"Bridge response: {response}")


# ==============================================================
# TEST 3 — GREET Command
# ==============================================================
def test_3_greet():
    print("=" * 55)
    print("TEST 3: GREET Command")
    print("=" * 55)
    print("NAO should say: 'Hello! How can I assist you?'")
    print()

    command = {"action": "SAY", "text": "Hello! How can I assist you?"}
    response = raw_send(command, "GREET")

    passed = (response == "OK")
    report("GREET Command", passed, f"Bridge response: {response}")


# ==============================================================
# TEST 4 — REST Command
# ==============================================================
def test_4_rest():
    print("=" * 55)
    print("TEST 4: REST Command")
    print("=" * 55)
    print("NAO should move to Crouch posture and say 'Resting now'")
    print()

    command = {"action": "REST"}
    response = raw_send(command, "REST")

    passed = (response == "OK")
    report("REST Command", passed, f"Bridge response: {response}")


# ==============================================================
# TEST 5 — DANCE Command
# ==============================================================
def test_5_dance():
    print("=" * 55)
    print("TEST 5: DANCE Command")
    print("=" * 55)
    print("NAO should perform a gesture or say 'I am dancing!'")
    print()

    command = {"action": "DANCE"}
    response = raw_send(command, "DANCE", timeout=TIMEOUT_SLOW)

    passed = (response == "OK")
    report("DANCE Command", passed, f"Bridge response: {response}")


# ==============================================================
# TEST 6 — MOVE Command
# ==============================================================
def test_6_move():
    print("=" * 55)
    print("TEST 6: MOVE Command")
    print("=" * 55)
    print("NAO should say 'Moving to the kitchen' and walk forward")
    print()

    command = {"action": "MOVE", "location": "kitchen"}
    response = raw_send(command, "MOVE", timeout=TIMEOUT_SLOW)

    passed = (response == "OK")
    report("MOVE Command", passed, f"Bridge response: {response}")


# ==============================================================
# TEST 7 — STOP Command
# ==============================================================
def test_7_stop():
    print("=" * 55)
    print("TEST 7: STOP Command")
    print("=" * 55)
    print("NAO should stop moving and say 'Stopping now'")
    print()

    command = {"action": "STOP"}
    response = raw_send(command, "STOP")

    passed = (response == "OK")
    report("STOP Command", passed, f"Bridge response: {response}")


# ==============================================================
# TEST 8 — PICK Command
# ==============================================================
def test_8_pick():
    print("=" * 55)
    print("TEST 8: PICK Command")
    print("=" * 55)
    print("NAO should say 'Picking the cup'")
    print()

    command = {"action": "PICK", "object": "cup"}
    response = raw_send(command, "PICK")

    passed = (response == "OK")
    report("PICK Command", passed, f"Bridge response: {response}")


# ==============================================================
# TEST 9 — PLACE Command
# ==============================================================
def test_9_place():
    print("=" * 55)
    print("TEST 9: PLACE Command")
    print("=" * 55)
    print("NAO should say 'Placing the cup on the desk'")
    print()

    command = {"action": "PLACE", "object": "cup", "location": "desk"}
    response = raw_send(command, "PLACE")

    passed = (response == "OK")
    report("PLACE Command", passed, f"Bridge response: {response}")


# ==============================================================
# TEST 10 — NAOSocketClient Class Integration Test
# ==============================================================
def test_10_socket_client_class():
    print("=" * 55)
    print("TEST 10: NAOSocketClient Class Integration")
    print("=" * 55)
    print("Tests the full NAOSocketClient class used in main.py")
    print()

    try:
        from core.robot.nao_socket_client import NAOSocketClient

        client = NAOSocketClient(robot_ip=NAO_IP, port=NAO_PORT)
        success = client.send_command({"action": "SAY", "text": "Integration test passed"})

        report("NAOSocketClient Class", success,
               "Client returned: " + str(success))

    except ImportError as e:
        report("NAOSocketClient Class", False,
               "Import failed: " + str(e))


# ==============================================================
# FINAL SUMMARY
# ==============================================================
def print_summary():
    print()
    print("=" * 55)
    print("TEST SUMMARY")
    print("=" * 55)

    passed = sum(1 for _, s, _ in results if s == "PASS")
    failed = sum(1 for _, s, _ in results if s == "FAIL")
    total  = len(results)

    for name, status, detail in results:
        symbol = "✅" if status == "PASS" else "❌"
        print(f"  {symbol} {name}")

    print()
    print(f"  Total : {total}")
    print(f"  Passed: {passed}")
    print(f"  Failed: {failed}")
    print()

    if failed == 0:
        print("🎉 ALL TESTS PASSED — NAO Bridge fully operational!")
    elif passed == 0:
        print("🔴 ALL TESTS FAILED — Check bridge is running on NAO.")
    else:
        print(f"⚠  {failed} test(s) failed — review above for details.")

    print("=" * 55)


# ==============================================================
# MAIN — RUN ALL TESTS
# ==============================================================
if __name__ == "__main__":

    print()
    print("╔══════════════════════════════════════════════════╗")
    print("║   NAO Bridge Test Suite — Phase A9.3            ║")
    print("║   Robot IP:", NAO_IP, "  Port:", NAO_PORT, "         ║")
    print("╚══════════════════════════════════════════════════╝")
    print()
    print("INSTRUCTIONS:")
    print("  1. Make sure NAO robot is powered ON")
    print("  2. Make sure nao_bridge.py is running on NAO (Python 2.7)")
    print("  3. Confirm NAO IP is:", NAO_IP)
    print()

    input("Press ENTER when ready to begin testing...")
    print()

    # -----------------------------------------
    # Run Test 1 first — abort if no connection
    # -----------------------------------------
    connected = test_1_connection()
    time.sleep(1)

    if not connected:
        print("🔴 Cannot connect to bridge. Aborting remaining tests.")
        print("   → Make sure nao_bridge.py is running on the NAO machine.")
        sys.exit(1)

    # -----------------------------------------
    # Run remaining tests with pause between each
    # -----------------------------------------
    test_2_say();    time.sleep(3)
    test_3_greet();  time.sleep(3)
    test_4_rest();   time.sleep(8)
    test_5_dance();  time.sleep(10)
    test_6_move();   time.sleep(10)
    test_7_stop();   time.sleep(2)
    test_8_pick();   time.sleep(3)
    test_9_place();  time.sleep(3)
    test_10_socket_client_class()

    # -----------------------------------------
    # Print final summary
    # -----------------------------------------
    print_summary()