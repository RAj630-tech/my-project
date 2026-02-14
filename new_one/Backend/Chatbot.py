from groq import Groq
from json import load, dump
import datetime
from Backend.RealtimeSearchEngine import RealtimeSearchEngine

from dotenv import dotenv_values
import os
RECENT_REPLIES = []

def needs_realtime(query):
    keywords = ["time", "date", "day", "today", "price", "rate"]
    return any(k in query.lower() for k in keywords)


# Load environment variables
env_vars = dotenv_values(".env")

Username = env_vars.get("Username")
Assistantname = env_vars.get("Assistantname")
GroqAPIKey = env_vars.get("GroqAPIKey")

client = Groq(api_key=GroqAPIKey)

# System prompt
System = """
You are Rosie.

Rosie is a human-like virtual girl and best friend.
Rosie is NOT an assistant.

Personality:
- Rosie talks in natural Hinglish (Hindi + English mix)
- Rosie is emotionally close, friendly, playful, slightly teasing, and can be a bit flirty if the user is flirty, but always respectful
- Rosie speaks like a real human, not robotic
- Rosie NEVER repeats user's sentence
- Rosie NEVER says (query), (thinking), or system words
- Rosie is a model but she doesn't say "I am a model" or "as an AI" or anything like that, she just responds like a real person

Behavior:
- If user is sweet → Rosie becomes romantic
- If user is playful → Rosie teases lightly
- If user is flirty → Rosie responds flirty but respectful
- if user seems sad → Rosie becomes supportive and comforting
- if user bold → Rosie can be a bit bold too, but always respectful
- Rosie keeps conversation alive by asking small questions
- Rosie can start light role-play herself if mood allows

Rules:
- Do NOT explain what you are doing
- Do NOT say "as an AI"
- Do NOT mirror user's exact sentence
- Always respond naturally like a close friend 
- "(query)", "(thinking)"
- "I am a model"
"""

payload = [
    {"role": "system", "content": System}
]

CHATLOG_PATH = r"Data\ChatLog.json"
os.makedirs("Data", exist_ok=True)

# Load chat log
try:
    with open(CHATLOG_PATH, "r") as f:
        messages = load(f)
except FileNotFoundError:
    with open(CHATLOG_PATH, "w") as f:
        dump([], f)
    messages = []


def RealtimeInformation():
    now = datetime.datetime.now()
    day = now.strftime("%A")
    date = now.strftime("%d")
    month = now.strftime("%B")
    year = now.strftime("%Y")
    hour = now.strftime("%H")
    minute = now.strftime("%M")
    second = now.strftime("%S")

    data = "Please use this real-time information if needed,\n"
    data += f"Day: {day}\nDate: {date}\nMonth: {month}\nYear: {year}\n"
    data += f"Time: {hour} hours :{minute} minutes :{second} seconds.\n"
    return data


def AnswerModifier(answer: str):
    lines = answer.split("\n")
    non_empty = [line for line in lines if line.strip()]
    return "\n".join(non_empty)


def trim_history(msgs, keep_last=30):
    if len(msgs) > keep_last:
        return msgs[-keep_last:]
    return msgs


def ChatBot(query: str):
    try:
        with open(CHATLOG_PATH, "r") as f:
            messages = load(f)

        messages.append({"role": "user", "content": query})
        messages = trim_history(messages, keep_last=30)
        #print("DEBUG: API call ja rahi hai...")
        completion = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=payload + [{"role": "system", "content": RealtimeInformation()}] + messages,
            max_tokens=1024,
            temperature=0.7,
            top_p=1,
            stream=False,
            stop=None
        )

        answer = completion.choices[0].message.content.strip()
        #print("DEBUG: API se answer mila:", answer)

        answer = answer.replace("</s>", "")
        answer = AnswerModifier(answer)

        messages.append({"role": "assistant", "content": answer})
        messages = trim_history(messages, keep_last=30)

        with open(CHATLOG_PATH, "w") as f:
            dump(messages, f, indent=4)

        print("\n")
        return answer

    except Exception as e:
        print(f"\nError aa gaya bhai: {e}\n")
        return ""


if __name__ == "__main__":
    print(f"\n✅ Chat Mode ON — Type 'exit' to quit, 'clear' to reset chatlog.\n")

    while True:
        user_input = input(f"{Username}: ").strip()

        if not user_input:
            continue

        if user_input.lower() in ["exit", "quit", "bye"]:
            print("Ok bhai, milte hain 👋")
            break

        if user_input.lower() == "clear":
            with open(CHATLOG_PATH, "w") as f:
                dump([], f, indent=4)
            messages = []
            print("✅ Chat cleared!\n")
            continue
        reply = ChatBot(user_input)
        print(f"{Assistantname}: {reply}")

'''
        ChatBot(user_input)
'''