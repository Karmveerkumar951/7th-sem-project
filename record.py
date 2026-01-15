import cv2
import time
import json
import os
import google.generativeai as genai
from datetime import datetime
from PIL import Image

# 1. SETUP API
genai.configure(api_key="")
model = genai.GenerativeModel('gemini-2.5-flash') # Use Flash for speed

# 2. CONFIGURATION
LOG_FILE = "surveillance_log.json"
CAPTURE_INTERVAL = 5 # Analyze 1 frame every 5 seconds to save API quota

def analyze_frame(frame):
    # Convert CV2 Frame (BGR) to RGB for Pillow
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(rgb_frame)

    # Prompt for Gemini
    prompt = (
        "Analyze this CCTV frame. Describe distinct people, their exact actions "
        "(drinking, walking, sitting), and objects visible. "
        "Be specific but concise."
    )
    
    try:
        response = model.generate_content([prompt, pil_image])
        return response.text.strip()
    except Exception as e:
        return f"Error analyzing frame: {e}"

def save_to_log(timestamp, description):
    entry = {
        "timestamp": timestamp,
        "description": description
    }
    
    # Load existing data
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r') as f:
            try:
                data = json.load(f)
            except:
                data = []
    else:
        data = []

    data.append(entry)

    # Write back to file
    with open(LOG_FILE, 'w') as f:
        json.dump(data, f, indent=2)
    
    print(f"[{timestamp}] Logged: {description}")

def main():
    cap = cv2.VideoCapture(0) # 0 is usually the default laptop camera
    last_capture_time = time.time()

    print("--- Surveillance System Started (Press 'q' to quit) ---")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Display the live feed
        cv2.imshow('Live Feed', frame)

        # Timer to capture frame every X seconds
        if time.time() - last_capture_time > CAPTURE_INTERVAL:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            description = analyze_frame(frame)
            save_to_log(timestamp, description)
            last_capture_time = time.time()

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()