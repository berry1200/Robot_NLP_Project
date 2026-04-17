# nao_port.py
# Run this in venv27 to find which port Choregraphe virtual robot is on.
# Usage: python nao_port.py
# if this doesn't find the port, check that Choregraphe is open and virtual robot is connected,
#  then check Connection menu for the actual port number and update TEST_PORTS in this script or just update the port in main.py script
import socket

ROBOT_IP   = "172.18.16.54"
TEST_PORTS = [9559, 9560, 9561, 9562, 52000, 52001, 52365, 54321, 5228, 12345]

print("Scanning for Choregraphe virtual robot on", ROBOT_IP, "...")
print("")

found = []
for port in TEST_PORTS:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(1.0)
        result = s.connect_ex((ROBOT_IP, port))
        s.close()
        if result == 0:
            found.append(port)
            print("  PORT", port, "  -- OPEN  <-- try this")
        else:
            print("  PORT", port, "  -- closed")
    except Exception as e:
        print("  PORT", port, "  -- error:", e)

print("")
if found:
    print("Use this in nao_bridge.py:")
    print("  NAOQI_PORT =", found[0])
else:
    print("No open ports found.")
    print("Make sure Choregraphe is open and virtual robot is connected.")
    print("Then check Connection menu for the actual port number.")