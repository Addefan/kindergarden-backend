# Локальный запуск

1. Склонировать репозиторий
    * `git clone https://gitlab.com/kpfu-itis/kfu-kindergarten/backend.git`
2. Создать базу данных для приложения
3. Установить библиотеки
    * `pip install -r requirements.txt`
4. Задать следующие переменные окружения:
    * `DEFAULT_PAGE_SIZE` - размер для пагинации (целое число)
    * `MAX_PAGE_SIZE` - максимальный размер пагинации (целое число)
    * `DB_HOST` - хост базы данных (строка)
    * `DB_NAME` - имя базы данных (строка)
    * `DB_USER` - имя пользователя базы данных (строка)
    * `DB_PASSWORD` - пароль пользователя базы данных (строка)
    * `BASE_HOST` - хост фронтенд-сервера (строка)
    * `EMAIL_HOST` - хост smtp провайдера (строка, например smtp.gmail.com)
    * `EMAIL_HOST_USER` - почта для рассылки (email строка)
    * `EMAIL_HOST_PASSWORD` - пароль почты для рассылки (строка)
    * `EMAIL_PORT` - порт для отправки email (для gmail - 587)
    * `SECRET_KEY` - секретный ключ Django приложения. Используется для обеспечения безопасности, например, подписи кук.
5. Запустить скрипт `manage.py` с параметром `migrate`
6. Запустить скрипт `manage.py` с параметром `loaddata users/fixtures/users.yaml`
    * Этот скрипт загружает 2 пользователей в базу данных.
        * Суперпользователь
            * `email - super@super.com, password - qwerty123`
        * Родитель
            * `email - t.testov@gmail.com, password - qwerty123`
7. Запустить скрипт `manage.py` с параметром `runserver`

Документация к API (пути):

* *Swagger (OpenAPI)* - `/swagger/`
* *redoc* - `/redoc/`

