# Import required libraries
from AppOpener import close, open as appopen
from webbrowser import open as webopen
from pywhatkit import search, playonyt
from dotenv import dotenv_values
from bs4 import BeautifulSoup
from rich import print
from groq import Groq
import webbrowser
import subprocess
import requests
import keyboard
import asyncio
import os

# Load environment variables
env_vars = dotenv_values(".env")
GroqAPIKey = env_vars.get("GroqAPIKey")

# CSS classes
classes = [
    "ZCbbwf", "hgKElc", "LTKOO sY7ric", "Z0lcw",
    "gsrt vk_bk FzvWSb YwPhnf", "pclqee",
    "tw-Data-text tw-text-small tw-ta", "IZ6rdc",
    "O5uR6d LTKOO vLyz6d",
    "webanswers-webanswers_table webanswers-table",
    "dDoNo ikb4Bb gsrt", "sXLaOe", "LwFkFe",
    "qv4Fg", "qW3wp", "kno-resdesc", "SPZz6b"
]

useragent = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/100.0.4896.75 Safari/537.36"
)

client = Groq(api_key=GroqAPIKey)

professional_responses = [
    "Your satisfaction is my top priority; feel free to reach out if there's anything else I can help you with.",
    "I'm at your service for any additional questions or support you may need—don't hesitate to ask."
]

messages = []


Username = env_vars.get("Username", "User")

SystemChatBot = [{
    "role": "system",
    "content": f"Hello, I am {Username}. You're a content writer. You have to write content like letters, codes, applications, essays, notes, songs, poems etc."
}]


'''
SystemChatBot = [{
    "role": "system",
    "content": f"Hello, I am {os.environ['Username']}, You're a content writer. You have to write content like letters, codes, applications, essays, notes, songs, poems etc."
}]
'''

def GoogleSearch(Topic):
    search(Topic)
    return True


def Content(Topic):

    def OpenNotepad(File):
        subprocess.Popen(["notepad.exe", File])

    def ContentWriterAI(prompt):
        messages.append({"role": "user", "content": prompt})

        completion = client.chat.completions.create(
            model="mixtral-8x7b-32768",
            messages=SystemChatBot + messages,
            max_tokens=2048,
            temperature=0.7,
            top_p=1,
            stream=True,
            stop=None
        )

        Answer = ""
        for chunk in completion:
            if chunk.choices[0].delta.content:
                Answer += chunk.choices[0].delta.content

        Answer = Answer.replace("</s>", "")
        messages.append({"role": "assistant", "content": Answer})
        return Answer

    Topic = Topic.replace("Content ", "")
    ContentByAI = ContentWriterAI(Topic)

    file_path = f"Data\\{Topic.lower().replace(' ', '')}.txt"
    with open(file_path, "w", encoding="utf-8") as file:
        file.write(ContentByAI)

    OpenNotepad(file_path)
    return True


def YouTubeSearch(Topic):
    webbrowser.open(
        f"https://www.youtube.com/results?search_query={Topic}"
    )
    return True


def PlayYoutube(query):
    playonyt(query)
    return True


def OpenApp(app, sess=requests.session()):
    try:
        appopen(app, match_closest=True, output=True, throw_error=True)
        return True

    except:

        def extract_links(html):
            soup = BeautifulSoup(html, "html.parser")
            links = soup.find_all("a", {"jsname": "UWckNb"})
            return [link.get("href") for link in links]

        def search_google(query):
            url = f"https://www.google.com/search?q={query}"
            headers = {"User-Agent": useragent}
            response = sess.get(url, headers=headers)
            return response.text if response.status_code == 200 else None

        html = search_google(app)
        if html:
            link = extract_links(html)[0]
            webopen(link)
            return True


def CloseApp(app):
    if "chrome" in app:
        pass
    else:
        try:
            close(app, match_closest=True, output=True, throw_error=True)
            return True
        except:
            return False


def System(command):

    def mute():
        keyboard.press_and_release("volume mute")

    def unmute():
        keyboard.press_and_release("volume mute")

    def volume_up():
        keyboard.press_and_release("volume up")

    def volume_down():
        keyboard.press_and_release("volume down")

    if command == "mute":
        mute()
    elif command == "unmute":
        unmute()
    elif command == "volume up":
        volume_up()
    elif command == "volume down":
        volume_down()

    return True


async def TranslateAndExecute(commands: list[str]):

    funcs = []

    for command in commands:

        if command.startswith("open "):
            if "open it" in command or command == "open file":
                pass
            else:
                funcs.append(
                    asyncio.to_thread(
                        OpenApp, command.removeprefix("open ")
                    )
                )

        elif command.startswith("close "):
            funcs.append(
                asyncio.to_thread(
                    CloseApp, command.removeprefix("close ")
                )
            )

        elif command.startswith("play "):
            funcs.append(
                asyncio.to_thread(
                    PlayYoutube, command.removeprefix("play ")
                )
            )

        elif command.startswith("content "):
            funcs.append(
                asyncio.to_thread(
                    Content, command.removeprefix("content ")
                )
            )

        elif command.startswith("google search "):
            funcs.append(
                asyncio.to_thread(
                    GoogleSearch,
                    command.removeprefix("google search ")
                )
            )

        elif command.startswith("youtube search "):
            funcs.append(
                asyncio.to_thread(
                    YouTubeSearch,
                    command.removeprefix("youtube search ")
                )
            )

        elif command.startswith("system "):
            funcs.append(
                asyncio.to_thread(
                    System, command.removeprefix("system ")
                )
            )

        else:
            print(f"No Function Found. For {command}")

    results = await asyncio.gather(*funcs)

    for result in results:
        yield result


async def Automation(commands: list[str]):
    async for _ in TranslateAndExecute(commands):
        pass
    return True
##  if __name__ == "__main__":
##    asyncio.run(Automation(["open notepad", "play despacito", "google search python programming"]))