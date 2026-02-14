import os
import json
from PyQt5.QtWidgets import QWidget, QVBoxLayout
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import QUrl, QObject, pyqtSlot
from PyQt5.QtWebChannel import QWebChannel


class Bridge(QObject):
    def __init__(self, window):
        super().__init__()
        self.window = window

    @pyqtSlot()
    def loginSuccess(self):
        os.makedirs("Data", exist_ok=True)
        with open("Data/login_status.json", "w") as f:
            json.dump({"logged_in": True}, f)

        #print("✅ Login success flag saved")
        self.window.close()


class WebLogin(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Login")
        self.setFixedSize(1200, 700)

        layout = QVBoxLayout(self)
        self.browser = QWebEngineView()
        layout.addWidget(self.browser)

        html_path = os.path.abspath("Frontend/index.html")
        self.browser.load(QUrl.fromLocalFile(html_path))

        self.channel = QWebChannel()
        self.bridge = Bridge(self)
        self.channel.registerObject("qt", self.bridge)
        self.browser.page().setWebChannel(self.channel)
