from Frontend.GUI import (
    GraphicalUserInterface,
    SetAssistantStatus,
    ShowTextToScreen,
    TempDirectoryPath,
    SetMicrophoneStatus,
    AnswerModifier,
    QueryModifier,
    GetMicrophoneStatus,
    GetAssistantStatus
)
from Backend.SpeechToText import SpeechRecognition   

from Backend.Model import FirstLayerDMM




from Backend.RealtimeSearchEngine import RealtimeSearchEngine
from Backend.Automation import Automation
from Backend.SpeechToText import SpeechRecognition
from Backend.Chatbot import ChatBot
from Backend.TextToSpeech import TextToSpeech
from dotenv import dotenv_values
from asyncio import run
from time import sleep
from PyQt5.QtWidgets import QApplication
from Frontend.WebLogin import WebLogin
import sys
import os
import json
import threading
import subprocess


env_vars = dotenv_values(".env")
Username = env_vars.get("Username")
Assistantname = env_vars.get("Assistantname")

DefaultMessage = f"{Username} : Hello {Assistantname}, How are you?\n{Assistantname} : Welcome {Username}. I am doing well. How may i help you?"

subprocesses = []
Functions = ["open", "close", "play", "system", "content", "google search", "youtube search"]


# ✅ ADDED (Typed chat support)
def GetTypedQuery():
    path = TempDirectoryPath("TypedQuery.data")
    if not os.path.exists(path):
        return ""

    with open(path, "r", encoding="utf-8") as file:
        data = file.read().strip()

    if data:
        with open(path, "w", encoding="utf-8") as file:
            file.write("")
        return data

    return ""
# ✅ END ADDED


def ShowDefaultChatIfNoChats():
    File = open(r'Data\ChatLog.json', "r", encoding='utf-8')
    if len(File.read()) < 5:
        with open(TempDirectoryPath('Database.data'), 'w', encoding='utf-8') as file:
            file.write("")

        with open(TempDirectoryPath('Responses.data'), 'w', encoding='utf-8') as file:
            file.write(DefaultMessage)


def ReadChatLogJson():
    with open(r'Data\ChatLog.json', 'r', encoding='utf-8') as file:
        chatlog_data = json.load(file)
    return chatlog_data


def ChatLogIntegration():
    json_data = ReadChatLogJson()
    formatted_chatlog = ""
    for entry in json_data:
        if entry["role"] == "user":
            formatted_chatlog += f"User: {entry['content']}\n"
        elif entry["role"] == "assistant":
            formatted_chatlog += f"Assistant: {entry['content']}\n"
    formatted_chatlog = formatted_chatlog.replace("User", Username + " ")
    formatted_chatlog = formatted_chatlog.replace("Assistant", Assistantname + " ")

    with open(TempDirectoryPath('Database.data'), 'w', encoding='utf-8') as file:
        file.write(AnswerModifier(formatted_chatlog))


def ShowChatsOnGUI():
    File = open(TempDirectoryPath('Database.data'), 'r', encoding='utf-8')
    Data = File.read()
    if len(str(Data)) > 0:
        lines = Data.split('\n')
        result = '\n'.join(lines)
        File.close()
        File = open(TempDirectoryPath('Responses.data'), "w", encoding='utf-8')
        File.write(result)
        File.close()


def InitialExecution():
    SetMicrophoneStatus("False")
    ShowTextToScreen("")
    ShowDefaultChatIfNoChats()
    ChatLogIntegration()
    ShowChatsOnGUI()


InitialExecution()


def MainExecution():

    TaskExecution = False
    ImageExecution = False
    ImageGenerationQuery = ""

    SetAssistantStatus("Listening...")

    # ✅ ADDED (Prefer typed query if available, else SpeechRecognition)
    TypedQuery = GetTypedQuery()
    '''
    if TypedQuery:
        Query = TypedQuery
    else:
        '''
    Query = SpeechRecognition()
    # ✅ END ADDED

    # ShowTextToScreen(f"{Username} : {Query}")
    SetAssistantStatus("Thinking...")
    Decision = FirstLayerDMM(Query)

    print("")
    print(f"Decision : {Decision}")
    print("")

    G = any([i for i in Decision if i.startswith("general")])
    R = any([i for i in Decision if i.startswith("realtime")])

    Mearged_query = " and ".join(
        [" ".join(i.split()[1:]) for i in Decision if i.startswith("general") or i.startswith("realtime")]
    )

    for queries in Decision:
        if queries.startswith("general"):
            QueryFinal = queries.replace("general ", "").strip()
            if not QueryFinal or QueryFinal == "chat":
                QueryFinal = "hello"
                Answer = ChatBot(QueryModifier(QueryFinal))
                ShowTextToScreen(f"{Assistantname} : {Answer}")
                SetAssistantStatus("Answering ...")
                TextToSpeech(Answer)
                return True
            ImageGenerationQuery = str(queries)
            ImageExecution = True

    for queries in Decision:
        if TaskExecution == False:
            if any(queries.startswith(func) for func in Functions):
                run(Automation(list(Decision)))
                TaskExecution = True

    if ImageExecution == True:

        with open(r"Frontend\Files\ImageGeneration.data", "w") as file:
            file.write(f"{ImageGenerationQuery},True")

        try:
            p1 = subprocess.Popen(['python', r'Backend\ImageGeneration.py'],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            stdin=subprocess.PIPE, shell=False)
            subprocesses.append(p1)

        except Exception as e:
            print(f"Error starting ImageGeneration.py: {e}")

    if G and R or R:

        SetAssistantStatus("Searching ...")
        Answer = RealtimeSearchEngine(QueryModifier(Mearged_query))
        ShowTextToScreen(f"{Assistantname} : {Answer}")
        SetAssistantStatus("Answering ...")
        TextToSpeech(Answer)
        return True

    else:
        for Queries in Decision:

            if "general" in Queries:
                SetAssistantStatus("Thinking...")
                QueryFinal = Queries.replace("general ", "")
                Answer = ChatBot(QueryModifier(QueryFinal))
                ShowTextToScreen(f"{Assistantname} : {Answer}")
                SetAssistantStatus("Answering ...")
                TextToSpeech(Answer)
                return True

            elif "realtime" in Queries:
                SetAssistantStatus("Searching ...")
                QueryFinal = Queries.replace("realtime ", "")
                Answer = RealtimeSearchEngine(QueryModifier(QueryFinal))
                ShowTextToScreen(f"{Assistantname} : {Answer}")
                SetAssistantStatus("Answering ...")
                TextToSpeech(Answer)
                return True

            elif "exit" in Queries:
                QueryFinal = "Okay, Bye!"
                Answer = ChatBot(QueryModifier(QueryFinal))
                ShowTextToScreen(f"{Assistantname} : {Answer}")
                SetAssistantStatus("Answering ...")
                TextToSpeech(Answer)
                SetAssistantStatus("Answering ...")
                os._exit(1)


''' def FirstThread():

    while True:

        CurrentStatus = GetMicrophoneStatus()

        if CurrentStatus == "True":
            MainExecution()

        else:
            AIStatus = GetAssistantStatus()

            if "Available..." in AIStatus:
                sleep(0.1)

            else:
                SetAssistantStatus("Available...")
'''
# testing typed chat 
''' def FirstThread():
    while True:
        typed = GetTypedQuery()
        if typed:
            # typed query ko wapas file me daal do taaki MainExecution read kare
            with open(TempDirectoryPath("TypedQuery.data"), "w", encoding="utf-8") as f:
                f.write(typed)
            MainExecution()
        else:
            if GetAssistantStatus() != "Available...":
                SetAssistantStatus("Available...")
            sleep(0.1)
'''

'''
def FirstThread():
    while True:
        typed = GetTypedQuery()
        mic = GetMicrophoneStatus()

        if typed:
            with open(TempDirectoryPath("TypedQuery.data"), "w", encoding="utf-8") as f:
                f.write(typed)
            MainExecution()

        elif mic == "True":
            MainExecution()

        else:
            if GetAssistantStatus() != "Available...":
                SetAssistantStatus("Available...")
            sleep(0.1)
'''




def FirstThread():
    while True:
        typed = GetTypedQuery()
        mic = GetMicrophoneStatus()

        if typed:
            # 👇 DIRECT query pass
            SetAssistantStatus("Thinking...")
            Decision = FirstLayerDMM(typed)

            for q in Decision:
                if q.startswith("general"):
                    QueryFinal = q.replace("general ", "")
                    Answer = ChatBot(QueryModifier(QueryFinal))
                    ShowTextToScreen(f"{Assistantname} : {Answer}")
                    TextToSpeech(Answer)
                    break

        elif mic == "True":
            MainExecution()

        else:
            if GetAssistantStatus() != "Available...":
                SetAssistantStatus("Available...")
            sleep(0.1)


def SecondThread():

    GraphicalUserInterface()


'''
if __name__ == "__main__":
    thread2 = threading.Thread(target=FirstThread, daemon=True)
    thread2.start()
    SecondThread()
'''    
if __name__ == "__main__":
    app = QApplication(sys.argv)

    if not os.path.exists("Data/login_status.json"):
        with open("Data/login_status.json", "w") as f:
            json.dump({"logged_in": False}, f)

    with open("Data/login_status.json", "r") as f:
        logged_in = json.load(f).get("logged_in", False)

    if not logged_in:
        login = WebLogin()
        login.show()
        app.exec_()

        # 🔁 App बंद होने के बाद दुबारा check
        with open("Data/login_status.json", "r") as f:
            logged_in = json.load(f).get("logged_in", False)

    if logged_in:
        print("ladle rosi agyi hai")

        InitialExecution()

        thread2 = threading.Thread(target=FirstThread, daemon=True)
        thread2.start()

        GraphicalUserInterface()

        sys.exit(app.exec_())
        print("GraphicalUserInterface called")

