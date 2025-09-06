import sqlite3
import sys
import threading

import windows.auth_win as auth

import globals as gl

from PyQt5.QtWidgets import QApplication


debug=1


def start_game(cursor,connect, user_id):
    import game.game as gm
    print(user_id)
    main = gm.Main(cursor,connect, user_id)
    main.game_loop()

def start_auth(connect, cursor):
    app = QApplication(sys.argv)

    auth_window = auth.AuthWindow(connect, cursor, start_game)  # Создаем окно авторизации
    auth_window.show()  # Показываем окно

    sys.exit(app.exec_())

def main():
    connect=sqlite3.connect("database//database.db", check_same_thread=False)
    cursor=connect.cursor()
    if debug:
        start_game(cursor,connect,1)
    else:
        start_auth(cursor,connect)

if __name__ == "__main__":
    main()
