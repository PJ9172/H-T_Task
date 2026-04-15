import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

# Getting API KEY from .env
API_KEY = os.getenv('API_KEY')

# configuring genai with API KEY
try:
    genai.configure(api_key=API_KEY)
except:
    print("Error! The GEMINI_API_KEY was not found.")
    exit()

# Creating model of genai
model = genai.GenerativeModel('gemini-2.5-flash')

# Starting chat without history
chat = model.start_chat(history=[])

print("You are using gemini 2.5 flash !!!!")
print("="*70)

while True:
    # Accepting input 
    user_input = input("You : ")

    # Checking for none in input
    if not user_input.strip():
        print("Enter something to work on it..!!")
        continue

    #  Checking for exit the model
    if user_input.lower() == "exit":
        print("Thanks for using gemini!!!")
        break

    # Query the genai & getting response
    try:
        response = chat.send_message(user_input, stream=True)

        print("Gemini : ")
        for chunk in response:
            print(chunk.text, end="")
        print("\n")

    except:
        print("There is an error to get response..!!!")
        print("\n")
