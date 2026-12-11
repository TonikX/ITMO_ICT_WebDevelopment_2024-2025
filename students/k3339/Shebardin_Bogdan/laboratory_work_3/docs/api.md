# API

Для защищённых endpoints передавайте токен в заголовке `Authorization: Token <key>`. Получить токен можно через Djoser: `POST /auth/token/login/` с `username` и `password`. Базовая страница API аэропорта: `/api/airport/`.

<a id="airport-api"></a>

## Лабораторная работа — аэропорт

Для демонстрационного наполнения БД выполните в терминале `python manage.py seed_airport_demo`. Команда создаёт владельца аэропорта, две авиакомпании, марки и типы самолётов, маршруты, борта, работников, рейсы, остановку и экипажи.

### CRUD

Все ресурсы поддерживают `GET` списка, `POST`, `GET` объекта, `PUT`, `PATCH` и `DELETE` по адресу объекта. Используйте `id` из ответа для адреса объекта.

| Ресурс | URL |
|---|---|
| Организации | `/api/airport/organizations/` |
| Марки самолётов | `/api/airport/brands/` |
| Типы самолётов | `/api/airport/aircraft-types/` |
| Борты | `/api/airport/aircraft/` |
| Маршруты | `/api/airport/routes/` |
| Рейсы | `/api/airport/flights/` |
| Работники | `/api/airport/employees/` |

При создании связанных объектов передаются поля вида `brand_id`, `carrier_id`, `aircraft_type_id`, `route_id`, `aircraft_id`, `organization_id`. Ответы включают связанные объекты. В рейс вложены маршрут с разрешёнными типами самолётов, борт, остановки и экипаж; в маршрут вложены допустимые типы самолётов.

### Вложенные связи и допуски

| Методы | URL | Назначение |
|---|---|---|
| GET, POST | `/api/airport/routes/{route_id}/aircraft-types/` | M:N: получить или добавить допуск типа самолёта к маршруту |
| GET, PUT, PATCH, DELETE | `/api/airport/routes/{route_id}/aircraft-types/{aircraft_type_id}/` | Просмотр, изменение активности/примечания или удаление допуска |
| GET, POST | `/api/airport/flights/{flight_id}/stops/` | 1:N: список и добавление транзитных остановок |
| GET, PUT, PATCH, DELETE | `/api/airport/flights/{flight_id}/stops/{sequence_no}/` | Изменение или удаление остановки рейса |
| GET, POST | `/api/airport/flights/{flight_id}/crew/` | M:N с атрибутами: экипаж, роль и допуск |
| GET, PUT, PATCH, DELETE | `/api/airport/flights/{flight_id}/crew/{employee_id}/` | Изменение роли/допуска или удаление назначения |

Чтобы создать рейс, сначала добавьте для маршрута допустимый тип самолёта. Рейс отклоняется, если тип борта не допущен к маршруту, число билетов превышает вместимость, время прилёта не позже вылета или работник уже уволен. Для экипажа хранится отдельное поле `is_cleared`.

### Аналитика варианта

| Метод | URL | Результат |
|---|---|---|
| GET | `/api/airport/analytics/most-frequent-brand/?route_id={id}` | Марка или марки с наибольшим числом рейсов на заданном маршруте |
| GET | `/api/airport/analytics/underfilled-routes/?threshold={0..100}` | Маршруты и рейсы с заполнением ниже порога в процентах |
| GET | `/api/airport/flights/{flight_id}/available-seats/` | Вместимость, проданные билеты и свободные места |
| GET | `/api/airport/analytics/aircraft-in-maintenance/` | Число бортов со статусом «в ремонте» |
| GET | `/api/airport/analytics/airlines/{organization_id}/employee-count/` | Число действующих работников авиакомпании |
| GET | `/api/airport/analytics/airport-owner-fleet/` | Общее число бортов владельцев аэропорта и разбивка по маркам с характеристиками |

### Аутентификация и аккаунт

| Метод | URL | Назначение |
|---|---|---|
| POST | `/auth/users/` | Регистрация пользователя (`username`, `password`; email опционален) |
| POST | `/auth/token/login/` | Получить токен по логину и паролю |
| POST | `/auth/token/logout/` | Отозвать токен текущего пользователя |
| GET | `/auth/users/me/` | Получить профиль текущего пользователя |
| POST | `/auth/users/set_password/` | Сменить пароль с авторизацией |
| GET | `/api/me/` | Краткий профиль текущего пользователя |
| GET | `/api/users/` | Список пользователей; доступен администратору |

## Практика 3.2 — воины

| Метод | URL | Действие |
|---|---|---|
| GET, POST | `/api/warriors/` | Список с вложенной профессией и навыками; создание |
| GET, PUT, PATCH, DELETE | `/api/warriors/{id}/` | Просмотр, изменение, удаление |
| GET, POST | `/api/skills/` | Список навыков и создание через APIView |
| GET | `/api/skills/{id}/` | Просмотр навыка |

Для создания и редактирования воина передавайте `profession_id` и список `skill_ids`; в GET-ответах профессия и навыки возвращаются вложенными объектами.

Демо-данные (профессии, навыки, 5 воинов и их уровни владения навыками) загружаются командой `python manage.py seed_warriors_demo`.

## Практика 3.1 — Django ORM

| Метод | URL | Действие |
|---|---|---|
| GET, POST | `/api/garage/drivers/` | Список/создание водителей |
| GET, PUT, PATCH, DELETE | `/api/garage/drivers/{id}/` | Nested GET и CRUD водителя |
| GET, POST | `/api/garage/cars/` | Список/создание автомобилей |
| GET, PUT, PATCH, DELETE | `/api/garage/cars/{id}/` | Nested GET и CRUD автомобиля |
| GET | `/api/garage/practice-queries/` | Учебные ORM-запросы |

Последний endpoint возвращает результаты всех заданий практики: фильтры по марке/имени/цвету/году, удостоверение выбранного примера водителя, агрегаты, группировку и сортировку с `distinct()`.
