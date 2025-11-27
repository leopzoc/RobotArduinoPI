import google.generativeai as genai
import os

# Using the key from the user's main.py diff
api_key = "AIzaSyDQXFA9UPsDIXZU53JqPVsE21xbu2au1to"
genai.configure(api_key=api_key)

print("Listing models...")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(m.name)
except Exception as e:
    print(f"Error: {e}")
