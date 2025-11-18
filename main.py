import tkinter as tk
from db_manager import DBManager
from gui import MainWindow

# Налаштування підключення 
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "admin",
    "database": "agro_db"
}

def main():
    # 1. Ініціалізація БД
    db = DBManager(**DB_CONFIG)

    # Перевірка з'єднання перед запуском вікна
    if not db.connect():
        print("Критична помилка: Немає з'єднання з базою даних!")
        return
    else:
        db.disconnect() # Закриваємо тестове з'єднання

    # 2. Запуск графічного інтерфейсу
    root = tk.Tk()
    
    # Передаємо об'єкт db у головне вікно, щоб воно могло робити запити
    app = MainWindow(root, db)
    
    root.mainloop()

if __name__ == "__main__":
    main()