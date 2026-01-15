import json
import os
import google.generativeai as genai

# 1. SETUP API
genai.configure(api_key="")
model = genai.GenerativeModel('gemini-2.5-flash')

LOG_FILE = "surveillance_log.json"

def ask_surveillance_system(user_question):
    # Load the logs
    if not os.path.exists(LOG_FILE):
        return "No data logs found."
    
    with open(LOG_FILE, 'r') as f:
        logs = json.load(f)

    # Convert JSON logs to a string context
    # This is the "RAG" (Retrieval Augmented Generation) part
    logs_text = json.dumps(logs, indent=2)

    prompt = f"""
    You are a security analyst. Here is the JSON log of events from a camera:
    {logs_text}

    Based ONLY on these logs, answer the following question: "{user_question}"
    
    Rules:
    1. If the event happened, say "YES" and provide the exact timestamp(s).
    2. If the event did not happen, say "NO".
    3. Do not make up information not present in the logs.
    """

    response = model.generate_content(prompt)
    return response.text

if __name__ == "__main__":
    while True:
        q = input("\nAsk the security system (or 'exit'): ")
        if q.lower() == 'exit':
            break
        
        print("Analyzing logs...")
        answer = ask_surveillance_system(q)
        print("\nANSWER:")
        print(answer)