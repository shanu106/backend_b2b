# main.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import json
from groq import Groq
from json import load, dump
import datetime
from dotenv import dotenv_values
from google import genai
from google.genai import types

# Load environment variables
env_vars = dotenv_values(".env")

Username =  "UNKNOWN USER"
Assistantname = "B2B ASSIST"
GroqAPIKey = env_vars.get("GroqAPIKey")

client = genai.Client(api_key="")

System = f"""Hello, I am {Username}. You are {Assistantname}, an AI powered n assistant for https://www.bytetobrain.in You must only use information from https://bytetobrain.in to answer user queries. 

"""

SystemChatBot = [
    {"role": "system", "content": System}
]

def RealTimeInformation():
    current_date_time = datetime.datetime.now()
    day = current_date_time.strftime("%A")
    date = current_date_time.strftime("%d")
    month = current_date_time.strftime("%B")
    year = current_date_time.strftime("%Y")
    hour = current_date_time.strftime("%H")
    minute = current_date_time.strftime("%M")
    second = current_date_time.strftime("%S")

    data = f"Please use this real time information if needed,\n"
    data += f"Day: {day}\nDate: {date}\nMonth: {month}\nYear: {year}\n"
    data += f"Time: {hour} hours:{minute} minutes:{second} seconds\n"
    return data

def AnswerModifier(Answer):
    lines = Answer.split("\n")
    non_empty_lines = [line for line in lines if line.strip()]
    modified_answer = "\n".join(non_empty_lines)
    return modified_answer

def ChatBot(Query):
    try:
        chat_log_path = r"Data\ChatLog.json"
        messages = []  # Default to an empty list

        # Check if file exists and is not empty
        if os.path.exists(chat_log_path) and os.path.getsize(chat_log_path) > 0:
            with open(chat_log_path, "r") as f:
                try:
                    messages = load(f)  # Attempt to load existing JSON
                except json.JSONDecodeError:
                    # Handle corrupted JSON by resetting the file
                    messages = []
                    with open(chat_log_path, "w") as wf:
                        dump(messages, wf)

        # Process user query
        messages.append({"role": "user", "content": f"{Query}"})

        

        client = genai.Client(api_key="AIzaSyAAd7Q2eyvgaAc3LLkKdXHHBpt2wpUaLWM")
        all_messages = ""

# Add system prompt
        all_messages += SystemChatBot[0]["content"] + "\n"

# Add real-time info
        all_messages += RealTimeInformation() + "\n"

# Add user messages
        for m in messages:
            all_messages += f"{m['role'].capitalize()}: {m['content']}\n"       
        completion= client._models.generate_content(
            model="gemini-2.0-flash",
            contents=System+ all_messages,
           
        )

        Answer = ""
    

        messages.append({"role": "assistant", "content": f"{completion.candidates[0].content.parts[0].text}"})

        # Write updated messages back to file
        with open(chat_log_path, "w") as f:
            dump(messages, f, indent=4)

        return messages[-1]["content"]

    except Exception as e:
        print(f"Error: {e}")
        return "An error occurred while processing your request. Please try again later."

# FastAPI setup
app = FastAPI()

# CORS middleware to allow requests from React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173","http://localhost:3000" ],  # Allow Vite's dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request model
class ChatRequest(BaseModel):
    query: str

# Chat endpoint
@app.post("/chat")
async def chat(request: ChatRequest):
    response = ChatBot(request.query)
    return {"response": response}

# Run the FastAPI app
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)