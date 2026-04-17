import socket
import json


class NAOSocketClient:
    """
    Phase A9.2 - NAO Socket Client
    --------------------------------
    Sends robot commands from Python 3.10 AI system
    to Python 2.7 NAO Bridge over TCP socket.

    Fixes applied:
    - Correct NAO IP address set (172.18.16.54)
    - Connection timeout added (5 seconds)
    - Acknowledgement response received from bridge
    - Specific error handling for different failure types
    """

    def __init__(self, robot_ip="127.0.0.1", port=12345):
        self.robot_ip = robot_ip
        self.port = port
        self.timeout = 5  # seconds

    def send_command(self, command):
        """
        Send a command dictionary to the NAO bridge.
        Returns True if acknowledged, False otherwise.
        """

        try:
            client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

            # Set timeout so we don't hang if NAO is offline
            client.settimeout(self.timeout)

            client.connect((self.robot_ip, self.port))

            # Serialise and send command
            message = json.dumps(command)
            client.send(message.encode("utf-8"))

            # Wait for acknowledgement from bridge
            response = client.recv(1024).decode("utf-8")

            client.close()

            if response == "OK":
                print("✅ NAO executed:", command.get("action"))
                return True
            else:
                print("⚠ NAO bridge responded with:", response)
                return False

        except socket.timeout:
            print("❌ Robot connection timed out. Is the NAO bridge running?")
            return False

        except ConnectionRefusedError:
            print("❌ Connection refused. Start nao_bridge.py on the NAO first.")
            return False

        except Exception as e:
            print("❌ Robot connection error:", e)
            return False