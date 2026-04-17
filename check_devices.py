 # test file to check if sounddevice can access audio devices, run this in venv27 to check if it can access the microphone for recording audio,
 # if this doesn't work, check that your microphone is properly connected and that you have the correct drivers installed,
 # also check that you have the correct permissions to access the microphone on your operating system
import sounddevice as sd

print(sd.query_devices())

