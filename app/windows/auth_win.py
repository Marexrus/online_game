import sys

from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QLabel, QLineEdit, QPushButton,QLayout,QCheckBox, QMessageBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QCursor

class AuthWindow(QMainWindow):
    def __init__(self, cursor,connect, func):
        super().__init__()
        self.setWindowTitle("Авторизация")
        self.setGeometry(700,300,430,500)

        # Основные переменные
        self.login_objects = []
        self.reg_objects = []

        self.username = None
        self.password = None
        self.connect = connect  # параметры подключения к БД
        self.cursor = cursor  # курсор БД

        self.func=func

        self.init_main()
        self.init_login()
        self.draw_objects()
        self.setup_connections()
        self.set_style()

    def init_main(self):
        self.btn_is_login = QPushButton('Вход', self)
        self.btn_is_login.setObjectName("btn_choice")
        self.btn_is_login.setGeometry(50, 10, 100, 50)  # x, y, width, height

        self.btn_is_reg = QPushButton('Регистрация', self)
        self.btn_is_reg.setObjectName("btn_choice")
        self.btn_is_reg.setGeometry(170, 10, 210, 50)

    def init_login(self):
        """Инициализация интерфейса входа в аккаунт"""
        self.lb_login = QLabel("Логин", self)
        self.login_objects.append(self.lb_login)

        self.line_login = QLineEdit(self)
        self.login_objects.append(self.line_login)
        self.line_login.setPlaceholderText("Введите логин...")

        self.lb_password = QLabel("Пароль", self)
        self.login_objects.append(self.lb_password)

        self.line_password = QLineEdit(self)
        self.line_password.setPlaceholderText("Введите пароль...")
        self.login_objects.append(self.line_password)

        self.checkbox = QCheckBox("Запомнить меня", self)
        self.login_objects.append(self.checkbox)

        self.btn_login = QPushButton("Войти", self)
        self.login_objects.append(self.btn_login)

        for el in self.login_objects:
            el.setObjectName("login_objects")

    def draw_objects(self):
        self.lb_login.setGeometry(5000,80,200,60)
        self.line_login.setGeometry(50, 180, 335, 45)
        self.lb_password.setGeometry(5000, 210, 200, 60)
        self.line_password.setGeometry(50, 260, 335, 45)
        self.checkbox.setGeometry(50, 315, 400, 60)
        self.btn_login.setGeometry(50, 370, 335, 50)

    def setup_connections(self):
        """Настройка подключений сигналов"""
        self.btn_login.clicked.connect(self.handle_login)
        #self.btn_cancel.clicked.connect(self.close)

    def load_stylesheet(self,filename):
        with open(filename, "r") as f:
            return f.read()

    def set_style(self):
        stylesheet = self.load_stylesheet("windows/style.css")
        self.setStyleSheet(stylesheet)

    def handle_login(self):
        """Обработка попытки входа"""

        login=self.line_login.text()
        password=self.line_password.text()
        if not login and not password:
            self.close()
            self.func(self.cursor,self.connect, 1)

        self.cursor.execute("""SELECT id, password FROM users WHERE login = ?""", [login])
        user_data = self.cursor.fetchone()

        if not user_data:
            #QMessageBox.warning(None, "Внимание", "Такого пользователя нет")
            self.line_login.setPlaceholderText('Пользователь не существует')
            self.line_login.clear()
            self.line_password.clear()
        else:
            user_id, user_password = user_data

            if user_password == password:
                self.close()
                self.func(self.cursor,self.connect, user_id)
            else:
                self.line_password.setPlaceholderText('Неверный пароль')
                self.line_password.clear()

    def authenticate(self, username, password):
        """Заглушка для проверки авторизации"""
        # Здесь должна быть реальная логика проверки авторизации
        # Например, проверка в базе данных
        return username == "admin" and password == "12345"  # Пример простой проверки

    def closeEvent(self, event):
        event.accept()

    def mousePressEvent(self, event):
        position = event.pos()
        print(f"Клик на позиции: {position.x()}, {position.y()}")

# insert into users(login,password) values('f', '');
# update users set password = 1234 where login = "f"