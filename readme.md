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
# HTTP-запросы на сайт
## Пользователь
Примечание:
* В примере запросы отправляются на localhost:8000, в реалии - на backend-сервер
* В json объектах, значения помеченные `(?)` являются необязательными
```http request
### Регистрация пользователя
POST http://localhost:8000/api/v1/users/
Content-Type: application/json

{
  "email": "почта@gmail.com",
  "password": "пароль",
  "first_name": "Имя",
  "last_name": "Фамилия",
  "patronymic": "Отчество (?)",
  "code": "Код для регистрации специалистов (?)"
}

### Получение токена авторизации
POST http://localhost:8000/api/v1/users/login/
Content-Type: application/json

{
  "email": "почта@gmail.com",
  "password": "пароль"
}

### Удаление токена авторизации (logout)
POST http://localhost:8000/api/v1/users/logout/
Authorization: Token db20e087b1b1a45cfe4b8208a03c08bbe3d57d7b

### Подтверждение почты
POST http://localhost:8000/api/v1/users/confirm/
Content-Type: application/json

{
  "confirm_code": "d91722a5-b734-4198-9200-050ddb78dd4"
}

```