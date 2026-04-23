# Robot_NLP_Project
Noise-Resilient NLP for Improved Robot Interaction.  Technology Dissertation  CIS7000 st20318560 WRIT1 
# Noise-Resilient NLP for Improved Robot Interaction

**Author:** Berry James | 20318560  
**Institution:** Cardiff Metropolitan University  
**Module:** CIS7000 Technology Dissertation  
**Status:** Under review — International Journal of Social Robotics (Springer Q1/Q2)

---

## Project Overview
A safety-aware voice interaction system for the NAO V6 humanoid robot.
Combines Whisper ASR, fine-tuned BERT intent classification, and a
four-tier confidence-based safety decision layer to prevent unsafe
robot actions caused by misunderstood voice commands.

---

## System Requirements
- Python 3.10 (AI system)
- Python 2.7 (NAO bridge — requires NAOqi SDK)
- NAO V6 robot OR Choregraphe simulator
- GPU recommended for BERT training (CPU works for inference)

---

## Setup

### AI System (Python 3.10)
    python3.10 -m venv venv310
    venv310\Scripts\activate
    pip install -r requirements_venv310.txt

### NAO Bridge (Python 2.7)
    # Install Python 2.7 and NAOqi SDK manually first
    # See: https://developer.softbankrobotics.com
    C:\Python27\python.exe -m virtualenv venv27
    venv27\Scripts\activate
    # Copy NAOqi into venv27/Lib/site-packages/

---

## Train the BERT Model
    venv310\Scripts\activate
    python train_bert.py

## Run the System
    # Terminal 1 (venv27) — start bridge first
    python nao_bridge.py

    # Terminal 2 (venv310) — start AI system
    python main.py

## Run Stress Tests
    python stress_test.py

## Generate Evaluation Graphs
    python evaluate_system.py
    # Graphs saved to evaluation_results/

---

## Configuration
| Setting | Value |
|---------|-------|
| Socket Port | 12345 |
| NAO IP (real robot) | 172.18.16.54 |
| Bridge IP | 172.18.16.26 |
| ASR Reject Threshold | 0.30 |
| Execute Threshold | 0.99 |

---

## Key Files
| File | Purpose |
|------|---------|
| main.py | Main voice interaction loop |
| nao_bridge.py | Python 2.7 NAO bridge |
| train_bert.py | Fine-tune BERT on custom dataset |
| stress_test.py | Structured stress testing |
| evaluate_system.py | Generate evaluation graphs |

---

## Citation
If you use this work, please cite:
Jame, B. & Chew, E. (under review) Noise-Resilient NLP for Improved Robot Interaction, International Journal of Social Robotics (Q1/2)
Under review — International Journal of Social Robotics, Springer.
