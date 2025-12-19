import sys
import os

from PyQt6.QtWidgets import QApplication
from theme import APP_STYLE, LOGO_PATH
from views.ui.login_window import LoginWindow

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyleSheet(APP_STYLE)

    os.chdir(os.path.dirname(__file__))

    login = LoginWindow(logo_path=LOGO_PATH)
    login.show()

    sys.exit(app.exec())