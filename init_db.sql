-- Створюємо базу даних
CREATE DATABASE IF NOT EXISTS agro_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE agro_db;

-- 1. Таблиця посад (Довідник)
CREATE TABLE IF NOT EXISTS positions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    position_name VARCHAR(100) NOT NULL UNIQUE
);

-- 2. Таблиця працівників
CREATE TABLE IF NOT EXISTS employees (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    position_id INT,
    phone VARCHAR(20),
    FOREIGN KEY (position_id) REFERENCES positions(id) ON DELETE SET NULL
);

-- 3. Таблиця техніки (Трактори, комбайни)
CREATE TABLE IF NOT EXISTS machinery (
    id INT AUTO_INCREMENT PRIMARY KEY,
    machinery_name VARCHAR(100) NOT NULL, -- Наприклад: "John Deere 8R"
    registration_number VARCHAR(20) UNIQUE NOT NULL, -- Держ. номер
    year_manufacture YEAR
);

-- 4. Таблиця полів
CREATE TABLE IF NOT EXISTS fields (
    id INT AUTO_INCREMENT PRIMARY KEY,
    field_number VARCHAR(20) UNIQUE NOT NULL, -- Наприклад: "Поле №5-А"
    area_hactares DECIMAL(10, 2) NOT NULL, -- Площа в гектарах
    crop_type VARCHAR(100) -- Культура, що вирощується
);

-- 5. Таблиця видів робіт
CREATE TABLE IF NOT EXISTS operations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    operation_name VARCHAR(100) NOT NULL, -- Наприклад: "Оранка"
    unit_of_measure VARCHAR(20) NOT NULL, -- Наприклад: "га", "тонн", "годин"
    cost_per_unit DECIMAL(10, 2) NOT NULL -- Вартість за одиницю
);

-- 6. Журнал обліку робіт (Основна таблиця зв'язків)
CREATE TABLE IF NOT EXISTS work_log (
    id INT AUTO_INCREMENT PRIMARY KEY,
    work_date DATE NOT NULL,
    employee_id INT NOT NULL,
    machinery_id INT NOT NULL,
    field_id INT NOT NULL,
    operation_id INT NOT NULL,
    amount_done DECIMAL(10, 2) NOT NULL, -- Скільки зроблено (га/тонн)
    
    -- Зовнішні ключі
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE,
    FOREIGN KEY (machinery_id) REFERENCES machinery(id) ON DELETE CASCADE,
    FOREIGN KEY (field_id) REFERENCES fields(id) ON DELETE CASCADE,
    FOREIGN KEY (operation_id) REFERENCES operations(id) ON DELETE CASCADE
);