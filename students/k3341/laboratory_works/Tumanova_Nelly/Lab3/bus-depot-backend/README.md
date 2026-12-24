# Эндпонты
## `accounts` – авторизация

| Метод | URL | Что делает |
|---|---|---|
| POST | `/api/auth/login/` | Вход, возвращает `access`, `refresh` |
| POST | `/api/auth/refresh/` | Обновить `access` по `refresh` |
| POST | `/api/auth/register/` | Регистрация пользователя |
| GET | `/api/auth/me/` | Текущий пользователь |
| PATCH | `/api/auth/me/` | Изменить `email`, `first_name`, `last_name` |

## `people` – водители и персоны

| Метод | URL | Что делает |
|---|---|---|
| GET/POST | `/api/people/persons/` | Список / создание персон |
| GET/PUT/PATCH/DELETE | `/api/people/persons/<id>/` | Персона по id |
| GET/POST | `/api/people/driver-classes/` | Классы водителей |
| GET/PUT/PATCH/DELETE | `/api/people/driver-classes/<id>/` | Класс по id |
| GET/POST | `/api/people/drivers/` | Список / создание водителей |
| GET/PUT/PATCH/DELETE | `/api/people/drivers/<id>/` | Водитель по id |
| GET | `/api/people/drivers/by-class/` | Количество водителей по классам |
| GET | `/api/people/drivers/active/` | Активные водители |
| GET/POST | `/api/people/driver-downtimes/` | Простои водителей |
| GET/PUT/PATCH/DELETE | `/api/people/driver-downtimes/<id>/` | Простой по id |
| GET | `/api/people/driver-downtimes/by-date/?date=YYYY-MM-DD` | Простои на дату |

**Фильтры `GET /api/people/drivers/`**:
- `on_date=YYYY-MM-DD`
- `status=active|fired|all`
- `driver_class=<id>`
- `experience_min=`, `experience_max=`
- `age_min=`, `age_max=`

## `fleet` – автобусы

| Метод | URL | Что делает |
|---|---|---|
| GET/POST | `/api/fleet/bus-types/` | Типы автобусов |
| GET/PUT/PATCH/DELETE | `/api/fleet/bus-types/<id>/` | Тип по id |
| GET/POST | `/api/fleet/buses/` | Список / создание автобусов |
| GET/PUT/PATCH/DELETE | `/api/fleet/buses/<id>/` | Автобус по id |
| POST | `/api/fleet/buses/<id>/decommission/` | Списать автобус |
| GET/POST | `/api/fleet/downtimes/` | Простои автобусов |
| GET/PUT/PATCH/DELETE | `/api/fleet/downtimes/<id>/` | Простой по id |

**Фильтры `GET /api/fleet/buses/`**:
- `on_date=YYYY-MM-DD`
- `status=active|fired|all`
- `bus_type=<id>`
- `driver=<id>`
- `age_min=`, `age_max=`

**Фильтр `GET /api/fleet/downtimes/`**: `bus=<id>`.

## `routes` – маршруты и направления

| Метод | URL | Что делает |
|---|---|---|
| GET/POST | `/api/routes/routes/` | Список / создание маршрутов |
| GET/PUT/PATCH/DELETE | `/api/routes/routes/<id>/` | Маршрут по id |
| GET | `/api/routes/routes/<id>/day/?on_date=YYYY-MM-DD` | Маршрут на день: направления, слоты, рейсы, автобусы |
| GET | `/api/routes/routes/total-length/` | Общая протяжённость (если есть) |
| GET/POST | `/api/routes/directions/` | Направления |
| GET/PUT/PATCH/DELETE | `/api/routes/directions/<id>/` | Направление по id (с остановками) |
| GET/POST | `/api/routes/intervals/` | Интервалы движения |
| GET/PUT/PATCH/DELETE | `/api/routes/intervals/<id>/` | Интервал по id |
| GET/POST | `/api/routes/stops/` | Остановки |
| GET/PUT/PATCH/DELETE | `/api/routes/stops/<id>/` | Остановка по id |
| GET/POST | `/api/routes/direction-stops/` | Остановки направлений |
| GET/PUT/PATCH/DELETE | `/api/routes/direction-stops/<id>/` | Остановка направления по id |

**Фильтры**:
- `GET /api/routes/intervals/?direction=<id>`
- `GET /api/routes/direction-stops/?route=<id>&direction=<id>`

## `operations` – эксплуатация и отчёты

| Метод | URL | Что делает |
|---|---|---|
| GET/POST | `/api/operations/bus-routes/` | Закрепления автобусов за маршрутами |
| GET/PUT/PATCH/DELETE | `/api/operations/bus-routes/<id>/` | Закрепление по id |
| GET/POST | `/api/operations/driver-bus/` | Закрепления водителей за автобусами |
| GET/PUT/PATCH/DELETE | `/api/operations/driver-bus/<id>/` | Закрепление по id |
| POST | `/api/operations/driver-bus/reassign/` | Пересадить водителя |
| GET/POST | `/api/operations/flights/` | Рейсы |
| GET/PUT/PATCH/DELETE | `/api/operations/flights/<id>/` | Рейс по id |
| POST | `/api/operations/flights/<id>/set-status/` | Сменить статус рейса |
| GET | `/api/operations/reports/drivers-on-route/<route_id>/` | Водители на маршруте |
| GET | `/api/operations/reports/route-times/` | Время начала/конца движения |
| GET | `/api/operations/reports/total-length/` | Общая протяжённость |
| GET | `/api/operations/reports/not-on-line/?date=YYYY-MM-DD` | Не вышли на линию |
| GET | `/api/operations/reports/drivers-by-class/` | Водители по классам |
| GET | `/api/operations/reports/summary-report/` | Сводный отчёт по типам |

**Фильтры**:
- `GET /api/operations/flights/?driver=<id>&date_from=&date_to=&bus=<id>`
- `GET /api/operations/driver-bus/?bus=<id>&driver=<id>&on_date=`
- `GET /api/operations/bus-routes/?bus=<id>&route=<id>&on_date=`

## Служебные

| URL | Что делает |
|---|---|
| `/admin/` | Админка Django |
| `/api-auth/` | Логин/выход для браузерного API (если оставили) |
| `/api/schema/`, `/api/docs/` | Swagger, если подключили `drf-spectacular` |
