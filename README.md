## Инструкция по запуску приложения

1.  **Склонируйте репозиторий:**

    ```bash
    git clone https://github.com/mrMaks2/test_task.git
    cd test_task
    ```

2.  **Создайте виртуальное окружение:**

    ```bash
    python -m venv venv
    source venv/bin/activate  # Для Linux/Mac
    # или
    venv\Scripts\activate  # Для Windows
    ```

3.  **Установите зависимости:**

    ```bash
    pip install -r requirements.txt
    ```

4.  **Создайте файл .env на основе .env.example и добавьте ваш API ключ OpenAI:**

    ```bash
    cp .env.example .env - Linux/MacOS
    copy .env.example .env - Windows
    ```

5.  **Включите VPN на Вашем компьютере**


6.  **Запустите скрипт:**

    ```bash
    python main.py
    ```