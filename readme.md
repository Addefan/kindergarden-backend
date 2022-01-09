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
Authorization: Token TOKEN

### Подтверждение почты
POST http://localhost:8000/api/v1/users/confirm/
Content-Type: application/json

{
  "confirm_code": "confirm-code"
}

### Получить пользователя
GET http://127.0.0.1:8000/api/v1/users/12/
Authorization: Token TOKEN
```

## VB-MAPP

```http request
### Получить список vbmapp (информативной части)
GET http://127.0.0.1:8000/api/v1/vbmapps/
Authorization: Token TOKEN

### Получить список vbmapp уровня n
GET http://127.0.0.1:8000/api/v1/vbmapps/levels/n/
Authorization: Token TOKEN

### Получить vbmapp уровня n, для которых id информативной части = k
GET http://127.0.0.1:8000/api/v1/vbmapps/levels/n/?vbmapp=k
Authorization: Token TOKEN

### Редактировать vbmapp уровня n с id
PATCH http://127.0.0.1:8000/api/v1/vbmapps/levels/n/<id>/
Authorization: Token TOKEN
Content-Type: application/json

{
  "field1": 4,
  "field2": 3,
  ...
}

### Создать информативную vbmapp
POST http://127.0.0.1:8000/api/v1/vbmapps/
Authorization: Token TOKEN
Content-Type: application/json

{
  "tester": 1,
  "child_age": 3,
  "test_date": "2021-12-13",
  "color": "#000000",
  "child": 2
}


### Создать vbmapp 1 уровня
POST http://127.0.0.1:8000/api/v1/vbmapps/levels/1/
Authorization: Token TOKEN
Content-Type: application/json

{
  "id": 1,
  "mand": 5,
  "tact": 5,
  "behavior": 5,
  "visual_perception": 5,
  "game": 5,
  "social_skills": 5,
  "imitation": 5,
  "echo": 5,
  "spontaneous_vocal_behavior": 5,
  "vbmapp": 3
}

### Создать vbmapp 2 уровня
POST http://127.0.0.1:8000/api/v1/vbmapps/level/2/
Authorization: Token TOKEN
Content-Type: application/json

{
  "mand": 5,
  "tact": 5,
  "behavior": 5,
  "visual_perception": 5,
  "game": 5,
  "social_skills": 5,
  "imitation": 5,
  "echo": 5,
  "fhk_difference": 5,
  "intra_verbal_skills": 5,
  "linguistic": 5,
  "vbmapp": 1
}

### Создать vbmapp 3 уровня
POST http://127.0.0.1:8000/api/v1/vbmapps/levels/3/
Authorization: Token TOKEN
Content-Type: application/json

{
  "mand": 4,
  "tact": 5,
  "behavior": 5,
  "visual_perception": 5,
  "game": 5,
  "social_skills": 5,
  "reading": 5,
  "writing": 5,
  "fhk_difference": 5,
  "intra_verbal_skills": 5,
  "in_group_behavior": 5,
  "linguistic": 5,
  "vbmapp": 2
}
```

## Родитель

```http request
### Получить список родителей
GET http://127.0.0.1:8000/api/v1/parents/
Authorization: Token TOKEN

### Получить список родителей пользователя id
GET http://127.0.0.1:8000/api/v1/parents/?user=id
Authorization: Token TOKEN

### Создать родителя (текущему пользователю)
POST http://127.0.0.1:8000/api/v1/parents/
Authorization: Token TOKEN
Content-Type: application/json

{
  "first_name": "Имя",
  "last_name": "Фамилия",
  "patronymic": "Отчество (?)"
  "role": "Отец",
  "work_company": "Садик КФУ Мы вместе",
  "work_position": "Директор",
  "address_official": "Адрес пребывания",
  "address_real": "Фактический адрес пребывания",
  "phone": "+79123456789"
}

### Cоздать паспорт
POST http://127.0.0.1:8000/api/v1/passports/
Authorization: Token TOKEN
Content-Type: application/json

{
  "parent": 6,
  "series": 1111,
  "number": 111111,
  "received_at": "2021-12-31",
  "emitter": "Выдано УФМС мне мной и не мой",
  "emitter_unit_code": "111-111"
}

### Получить паспорт с id
GET http://127.0.0.1:8000/api/v1/passports/<id>/
Authorization: Token TOKEN

### Получить паспорта родителей текущего пользователя
GET http://127.0.0.1:8000/api/v1/passports/
Authorization: Token TOKEN

### Получить паспорт родителя с id
GET http://127.0.0.1:8000/api/v1/passports/?parent=id
Authorization: Token TOKEN
```

## Ребенок

Примечание:

* Создание ребенка имеет файловые поля
    * `birth_certificate_scan`
    * `medcomission_scan`
    * `disability_scan`
    * `registration_scan`

```http request
### Получить список детей
GET http://127.0.0.1:8000/api/v1/children/
Authorization: Token TOKEN

### Получить список детей пользователя id
GET http://127.0.0.1:8000/api/v1/children/?user=id
Authorization: Token TOKEN

### Создать объект ребенка (без сканов)
POST http://127.0.0.1:8000/api/v1/children/
Authorization: Token TOKEN
Content-Type: application/json

{
  "first_name": "Кузоватов",
  "last_name": "Дамир",
  "patronymic": "Рашидович",
  "birthdate": "2021-04-06",
  "address_official": "Нема",
  "address_real": "Тоже нема"
}

### Получить список анамнезов
GET http://127.0.0.1:8000/api/v1/children/anamnesis/
Authorization: Token TOKEN

### Получить анамнез ребенка id
GET http://127.0.0.1:8000/api/v1/children/anamnesis/?child=id
Authorization: Token TOKEN

### Создать анамнез ребенку
POST http://127.0.0.1:8000/api/v1/children/anamnesis/
Authorization: Token ddfb1d51b91426bdcf7a842bb0abbb7042e9562a
Content-Type: application/json

{
  "child": 4,
  "text": "Тестовый текст анамнеза"
}

### Получить список свидетельства о рождении детей
GET http://127.0.0.1:8000/api/v1/children/birthCertificate/
Authorization: Token TOKEN

### Получить свидетельство о рождении ребенка id
GET http://127.0.0.1:8000/api/v1/children/birthCertificate/?child=id
Authorization: Token TOKEN

### Создать свидетельство о рождении
POST http://127.0.0.1:8000/api/v1/children/birthCertificate
Authorization: Token TOKEN
Content-Type: application/json

{
  "series": "111111111",
  "number": "111111111",
  "received_at": "2021-12-25",
  "emitter": "Edsadasdasdasdasd",
  "child": 4
}

### Получить список медицинских данных детей
GET http://127.0.0.1:8000/api/v1/children/medicalData/
Authorization: Token TOKEN

### Получить медицинские данные ребенка id
GET http://127.0.0.1:8000/api/v1/children/birthCertificate/?child=id
Authorization: Token TOKEN

### Создать медицинские данные
POST http://127.0.0.1:8000/api/v1/children/medicalData/
Authorization: Token ddfb1d51b91426bdcf7a842bb0abbb7042e9562a
Content-Type: application/json

{
  "health_group": "sdasads",
  "medical_group_for_physical_education": "aqsdsad",
  "dispansery": "asdasdad",
  "allergy": "asdsada",
  "past_illnesses": "dasdasd",
  "injuries_and_operations": "adsdsdsa",
  "vaccinations": "sadsadsa",
  "mantoux": "dasdasd",
  "recommendations": "asdsadsad",
  "child": 5
}

### Получить список заявок на поступление
GET http://127.0.0.1:8000/api/v1/children/application/
Authorization: Token c6646886c3bc7951ff4974ec2fd4a0546b680f2e

### Получить список заявок на поступление ребенка id 
GET http://127.0.0.1:8000/api/v1/children/application/?child=id
Authorization: Token ddfb1d51b91426bdcf7a842bb0abbb7042e9562a

### Создать заявку на поступление ребенка
POST http://127.0.0.1:8000/api/v1/children/application/
Authorization: Token ddfb1d51b91426bdcf7a842bb0abbb7042e9562a
Content-Type: application/json

{
  "child": 5,
  "is_special_environ": true,
  "is_adapted_study": false,
  "start_study_at": "2022-01-01"
}
```

## Посещение

Примечание:

* Курсы, группы создаются через админ панель
* Для того чтобы изменить какое-то посещение достаточно снова отправить `POST` форму на эту же дату
* Статус `+` записывается в URL как `%2B`, так как `+` это спецсимвол URL

```http request
### Получить список индивидуальных посещений (курсов) детей
GET http://127.0.0.1:8000/api/v1/individualVisits/
Authorization: Token ddfb1d51b91426bdcf7a842bb0abbb7042e9562a

### Получить список индивидуальных посещений (курсов) ребенка id в год yyyy и месяц mm курса c со статусом s
GET http://127.0.0.1:8000/api/v1/individualVisits/?child=id&date__month=mm&date__year=yyyy&course=1&status=s
Authorization: Token ddfb1d51b91426bdcf7a842bb0abbb7042e9562a

### Создать индивидуальное посещение (курса) ребенком (статусы кириллицей)
POST http://127.0.0.1:8000/api/v1/individualVisits/
Authorization: Token ddfb1d51b91426bdcf7a842bb0abbb7042e9562a
Content-Type: application/json

{
  "date": "2021-10-10",
  "status": "В",
  "child": 1,
  "course": 1
}

### Получить список групповых посещений
GET http://127.0.0.1:8000/api/v1/groupVisits/
Authorization: Token ddfb1d51b91426bdcf7a842bb0abbb7042e9562a

### Получить список групповых посещений ребенка id в год yyyy и месяц mm со статусом s
GET http://127.0.0.1:8000/api/v1/groupVisits/?date__year=2021&date__month=12&child=1&status=s
Authorization: Token ddfb1d51b91426bdcf7a842bb0abbb7042e9562a
```
