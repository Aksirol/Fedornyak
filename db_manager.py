import mysql.connector
from mysql.connector import Error

class DBManager:
    def __init__(self, host, user, password, database):
        """Ініціалізація параметрів підключення."""
        self.config = {
            'host': host,
            'user': user,
            'password': password,
            'database': database
        }
        self.connection = None
        self.cursor = None

    def connect(self):
        """Встановлення з'єднання з БД."""
        try:
            self.connection = mysql.connector.connect(**self.config)
            if self.connection.is_connected():
                self.cursor = self.connection.cursor()
                # print("Успішне підключення до БД") # Для налагодження
                return True
        except Error as e:
            print(f"Помилка підключення: {e}")
            return False

    def disconnect(self):
        """Закриття з'єднання."""
        if self.connection and self.connection.is_connected():
            self.cursor.close()
            self.connection.close()

    def fetch_query(self, query, params=None):
        """
        Виконує SELECT запити і повертає дані.
        params: кортеж значень для безпечної підстановки (захист від SQL Injection).
        """
        try:
            self.connect()
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            result = self.cursor.fetchall()
            return result
        except Error as e:
            print(f"Помилка читання даних: {e}")
            return []
        finally:
            self.disconnect()

    def execute_query(self, query, params=None):
        """
        Виконує INSERT, UPDATE, DELETE запити.
        Повертає True, якщо успішно, інакше False.
        """
        try:
            self.connect()
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            self.connection.commit() # Зберігаємо зміни
            return True
        except Error as e:
            print(f"Помилка запису даних: {e}")
            return False
        finally:
            self.disconnect()

# --- Блок для тестування (запускається тільки якщо файл запущено напряму) ---
if __name__ == "__main__":
    # Заміни 'password' на твій реальний пароль від MySQL!
    db = DBManager("localhost", "root", "admin", "agro_db")
    
    if db.connect():
        print("З'єднання перевірено успішно!")
        db.disconnect()
    else:
        print("Не вдалося підключитися.")