from email.mime import text
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QTextEdit, QStackedWidget, QWidget,
    QLineEdit, QVBoxLayout, QHBoxLayout, QPushButton, QFrame, QLabel, QSizePolicy
)
from PyQt5.QtGui import QIcon, QPainter, QMovie, QColor, QFont, QPixmap
from PyQt5.QtCore import Qt, QSize, QTimer
from dotenv import dotenv_values
import sys
import os

# -------------------- ENV --------------------
env_vars = dotenv_values(".env")
Assistantname = env_vars.get("Assistantname", "Rosie")
Username = env_vars.get("Username", "User")

# -------------------- PATHS --------------------
current_dir = os.getcwd()
TempDirPath = rf"{current_dir}\Frontend\Files"
GraphicsDirPath = rf"{current_dir}\Frontend\Graphics"

def GraphicsDirectoryPath(filename):
    return rf"{GraphicsDirPath}\{filename}"

def TempDirectoryPath(filename):
    return rf"{TempDirPath}\{filename}"

# -------------------- ANSWER MODIFIER --------------------

def AnswerModifier(Answer):
    lines = Answer.split('\n')
    non_empty_lines = [line for line in lines if line.strip()]
    modified_answer = '\n'.join(non_empty_lines)
    return modified_answer
# -------------------- QUERY MODIFIER --------------------
def QueryModifier(Query):
    new_query = Query.lower().strip()
    query_words = new_query.split()
    question_words = ["how", "what", "who", "where", "when", "why", "which", "whose", "whom", "can you", "what's", "where's", "how's"]

    if any(word + " " in new_query for word in question_words):
        if query_words[-1][-1] in ['.', '?', '!']:
            new_query = new_query[:-1] + "?"
        else:
            new_query += "?"
    else:
        if query_words[-1][-1] in ['.', '?', '!']:
            new_query = new_query[:-1] + "."
        else:
            new_query += "."

    return new_query.capitalize()


# -------------------- FILE HELPERS --------------------
def ShowTextToScreen(text):
    with open(TempDirectoryPath("Responses.data"), "w", encoding="utf-8") as file:
        file.write(text)

def SetMicrophoneStatus(command):
    with open(TempDirectoryPath("Mic.data"), "w", encoding="utf-8") as file:
        file.write(command)

def GetMicrophoneStatus():
    with open(TempDirectoryPath("Mic.data"), "r", encoding="utf-8") as file:
        return file.read()

def SetAssistantStatus(status):
    with open(TempDirectoryPath("Status.data"), "w", encoding="utf-8") as file:
        file.write(status)

def GetAssistantStatus():
    with open(TempDirectoryPath("Status.data"), "r", encoding="utf-8") as file:
        return file.read()

def MicButtonInitialized():
    SetMicrophoneStatus("True")

def MicButtonClosed():
    SetMicrophoneStatus("False")


# ============================ CHAT SECTION ============================
class ChatSection(QWidget):
    def __init__(self):
        super().__init__()

        self.setStyleSheet("background-color: transparent;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 20, 25, 25)
        layout.setSpacing(12)

        # Chat area
        self.chat_text_edit = QTextEdit()
        self.chat_text_edit.setReadOnly(True)
        self.chat_text_edit.setFrameStyle(QFrame.NoFrame)
        #testing start
        self.chat_text_edit.setStyleSheet("""
        QTextEdit{
        background-color: transparent;
        color: #e5e7eb;
        border: none;
        font-size: 14px;
        }
        QTextEdit::viewport{
        background: transparent;
        }
        """)
        self.chat_text_edit.document().setDefaultStyleSheet("body{ background: transparent; }")
        self.chat_text_edit.setHtml("<body style='background:transparent;'></body>")
        self.chat_text_edit.setAutoFillBackground(False)

        self.chat_text_edit.setFrameStyle(QFrame.NoFrame)
        #new line
        self.chat_text_edit.setAttribute(Qt.WA_StyledBackground, True)

        layout.addWidget(self.chat_text_edit, stretch=1)

    

        # Status label (Available...)
        self.status_label = QLabel("Available...")
        self.status_label.setStyleSheet("color:#94a3b8; font-size:13px;")
        self.status_label.setAlignment(Qt.AlignRight)
        layout.addWidget(self.status_label)

        # Input row
        input_layout = QHBoxLayout()
        input_layout.setSpacing(10)

        self.input_line = QLineEdit()
        self.input_line.setPlaceholderText("Type here...")
        self.input_line.setStyleSheet("""
            QLineEdit{
                color:white;
                background:#0b1220;
                padding:12px;
                border-radius:12px;
                border:1px solid #1f2937;
                font-size:14px;
            }
            QLineEdit:focus{ border:1px solid #000000; }
        """)
        # new line 
        self.input_line.setFixedHeight(46)
        

        self.send_btn = QPushButton("Send")
        # new line 
        self.send_btn.setFixedHeight(46)
        self.send_btn.setCursor(Qt.PointingHandCursor)
        self.send_btn.setStyleSheet("""
            QPushButton{
                background:#000000;
                color:white;
                padding:12px 18px;
                border-radius:12px;
                font-weight:600;
                border:none;
            }
            QPushButton:hover{ background:#000000; }
            QPushButton:pressed{ background:#000000; }
        """)

        input_layout.addWidget(self.input_line, stretch=1)
        input_layout.addWidget(self.send_btn)
        layout.addLayout(input_layout)

        self.send_btn.clicked.connect(self.sendMessage)
        self.input_line.returnPressed.connect(self.sendMessage)

        # timer to load messages + status
        self.old_chat_message = ""
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.loadMessages)
        self.timer.timeout.connect(self.updateStatus)
        self.timer.start(200)

    '''def sendMessage(self):
        text = self.input_line.text().strip()
        if not text:
            return

        self.addMessage(f"{Username} : {text}")
        ShowTextToScreen(f"{Username} : {text}")
        self.input_line.clear() '''
    
    def sendMessage(self):
        text = self.input_line.text().strip()
        if not text:
            return

        # UI me user bubble show
        self.addMessage(f"{Username} : {text}")
    # backend ko typed query 
        with open(TempDirectoryPath("TypedQuery.data"), "w", encoding="utf-8") as f:
            f.write(text)

        self.input_line.clear()


    def loadMessages(self):
        try:
            with open(TempDirectoryPath("Responses.data"), "r", encoding="utf-8") as file:
                messages = file.read()
        except:
            return

        if not messages or self.old_chat_message == messages:
            return

        self.addMessage(messages)
        self.old_chat_message = messages

    def updateStatus(self):
        try:
            with open(TempDirectoryPath("Status.data"), "r", encoding="utf-8") as file:
                status = file.read().strip()
                if status:
                    self.status_label.setText(status)
        except:
            pass

    def addMessage(self, message: str):
        # bubble style: user vs bot
        is_user = message.strip().startswith(f"{Username} :")

        bubble_bg = "#2563eb" if is_user else "#111827"
        align = "flex-end" if is_user else "flex-start"

        safe_message = message.replace("\n", "<br>")

        html = f"""
        <div style="margin:10px 0; display:flex; justify-content:{align};">
            <div style="
                max-width:68%;
                background:{bubble_bg};
                color:white;
                padding:10px 14px;
                border-radius:16px;
                font-size:14px;
                line-height:1.45;
                border:1px solid #1f2937;
            ">
                {safe_message}
            </div>
        </div>
        """


        cursor = self.chat_text_edit.textCursor()
        cursor.insertHtml(html)
        cursor.insertBlock()
        self.chat_text_edit.setTextCursor(cursor)
        self.chat_text_edit.verticalScrollBar().setValue(
            self.chat_text_edit.verticalScrollBar().maximum()
        )


# ============================ HOME SCREEN ============================
class InitialScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        desktop = QApplication.desktop()
        screen_width = desktop.screenGeometry().width()
        screen_height = desktop.screenGeometry().height()
        self.setFixedWidth(screen_width)
        self.setFixedHeight(screen_height)

        self.setStyleSheet("""
        QWidget{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
            stop:0 #050816, stop:1 #0b1220);
        }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 120)
        layout.setSpacing(20)

        # RR Logo
        logo_label = QLabel()
        pixmap = QPixmap(GraphicsDirectoryPath("ChatGPT Image Jan 25, 2026, 08_56_51 AM.png"))
        pixmap = pixmap.scaled(240, 240, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        logo_label.setPixmap(pixmap)
        logo_label.setAlignment(Qt.AlignCenter)

        # mic icon
        self.icon_label = QLabel()
        mic_pix = QPixmap(GraphicsDirectoryPath("Mic_on.png.png")).scaled(70, 70, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.icon_label.setPixmap(mic_pix)
        self.icon_label.setAlignment(Qt.AlignCenter)
        self.icon_label.setCursor(Qt.PointingHandCursor)

        self.toggled = True
        self.icon_label.mousePressEvent = self.toggle_icon

        # status text
        self.label = QLabel("Available...")
        self.label.setStyleSheet("color:#e2e8f0; font-size:16px;")
        self.label.setAlignment(Qt.AlignCenter)

        layout.addStretch(1)
        layout.addWidget(logo_label)
        layout.addWidget(self.label)
        layout.addWidget(self.icon_label)
        layout.addStretch(1)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.SpeechRecogText)
        self.timer.start(200)

    def SpeechRecogText(self):
        try:
            with open(TempDirectoryPath("Status.data"), "r", encoding="utf-8") as file:
                messages = file.read().strip()
                if messages:
                    self.label.setText(messages)
        except:
            pass

    def toggle_icon(self, event=None):
        if self.toggled:
            self.icon_label.setPixmap(QPixmap(GraphicsDirectoryPath("Frontend/Graphics/Mic_on.png.png")).scaled(70, 70, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            MicButtonInitialized()
        else:
            self.icon_label.setPixmap(QPixmap(GraphicsDirectoryPath("Mic_off.png")).scaled(70, 70, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            MicButtonClosed()
        self.toggled = not self.toggled


# ============================ MESSAGE SCREEN ============================
class MessageScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        desktop = QApplication.desktop()
        screen_width = desktop.screenGeometry().width()
        screen_height = desktop.screenGeometry().height()

        self.setFixedHeight(screen_height)
        self.setFixedWidth(screen_width)

        self.setStyleSheet("""
        QWidget{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
            stop:0 #050816, stop:1 #0b1220);
        }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        chat_section = ChatSection()
        layout.addWidget(chat_section)


# ============================ TOP BAR ============================
class CustomTopBar(QWidget):
    def __init__(self, parent, stacked_widget):
        super().__init__(parent)
        self.stacked_widget = stacked_widget
        self.offset = None
        self.initUI()

    def initUI(self):
        self.setFixedHeight(60)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 10, 15, 10)
        layout.setSpacing(10)

        # Title container (logo + text)
        title_container = QWidget()
        title_layout = QHBoxLayout(title_container)
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(10)

        logo = QLabel()
        pix = QPixmap(GraphicsDirectoryPath("ChatGPT Image Jan 25, 2026, 08_56_51 AM.png")).scaled(34, 34, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        logo.setPixmap(pix)

        title_label = QLabel(f"{str(Assistantname).capitalize()} AI")
        title_label.setStyleSheet("color: white; font-size:18px; font-weight:600; background: transparent;")

        title_layout.addWidget(logo)
        title_layout.addWidget(title_label)

        # Buttons
        btn_style = """
        QPushButton{
            background-color: #111827;
            color: white;
            border: 1px solid #1f2937;
            padding: 8px 14px;
            border-radius: 10px;
        }
        QPushButton:hover{ background-color:#1f2937; }
        QPushButton:pressed{ background-color:#0b1220; }
        """

        home_button = QPushButton("Home")
        home_button.setCursor(Qt.PointingHandCursor)
        home_button.setStyleSheet(btn_style)
        home_button.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(0))

        message_button = QPushButton("Chat")
        message_button.setCursor(Qt.PointingHandCursor)
        message_button.setStyleSheet(btn_style)
        message_button.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(1))

        minimize_button = QPushButton("-")
        minimize_button.setCursor(Qt.PointingHandCursor)
        minimize_button.setStyleSheet(btn_style)
        minimize_button.clicked.connect(self.minimizeWindow)

        self.maximize_button = QPushButton("[]")
        self.maximize_button.setCursor(Qt.PointingHandCursor)
        self.maximize_button.setStyleSheet(btn_style)
        self.maximize_button.clicked.connect(self.maximizeWindow)

        close_button = QPushButton("X")
        close_button.setCursor(Qt.PointingHandCursor)
        close_button.setStyleSheet("""
        QPushButton{
            background-color:#7f1d1d;
            color:white;
            padding:8px 14px;
            border-radius:10px;
            border:none;
        }
        QPushButton:hover{ background-color:#991b1b; }
        """)
        close_button.clicked.connect(self.closeWindow)

        layout.addWidget(title_container)
        layout.addStretch(1)
        layout.addWidget(home_button)
        layout.addWidget(message_button)
        layout.addStretch(1)
        layout.addWidget(minimize_button)
        layout.addWidget(self.maximize_button)
        layout.addWidget(close_button)

        self.draggable = True

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("#0f172a"))
        super().paintEvent(event)

    def minimizeWindow(self):
        self.parent().showMinimized()

    def maximizeWindow(self):
        if self.parent().isMaximized():
            self.parent().showNormal()
        else:
            self.parent().showMaximized()

    def closeWindow(self):
        self.parent().close()

    def mousePressEvent(self, event):
        if self.draggable:
            self.offset = event.pos()

    def mouseMoveEvent(self, event):
        if self.draggable and self.offset:
            new_pos = event.globalPos() - self.offset
            self.parent().move(new_pos)


# ============================ MAIN WINDOW ============================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.initUI()

    def initUI(self):
        desktop = QApplication.desktop()
        screen_width = desktop.screenGeometry().width()
        screen_height = desktop.screenGeometry().height()

        stacked_widget = QStackedWidget(self)
        stacked_widget.addWidget(InitialScreen(self))
        stacked_widget.addWidget(MessageScreen(self))

        self.setGeometry(0, 0, screen_width, screen_height)

        top_bar = CustomTopBar(self, stacked_widget)
        self.setMenuWidget(top_bar)
        self.setCentralWidget(stacked_widget)

        self.setStyleSheet("background-color:#050816;")


def GraphicalUserInterface():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    GraphicalUserInterface()
