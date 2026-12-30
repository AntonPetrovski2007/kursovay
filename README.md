# Учебный стенд Docker + Loki + Grafana

Стенд предназначен только для локальной демонстрации курсового проекта. Он
создаёт безопасные синтетические события и не атакует внешние системы.

## Запуск

```bash
cd lab
docker --context default compose up -d --build
docker --context default compose ps
./scripts/generate-demo.sh
```

Grafana: <http://127.0.0.1:3000>

- пользователь: `admin`
- пароль: `course-demo-2026`
- дашборд: **Dashboards → Course Security Lab → Container Security Overview**

API: <http://127.0.0.1:18080/health>

## Что демонстрировать

1. `docker compose ps` — все контейнеры запущены.
2. Grafana → Explore → запрос `{service="auth-api"} | json`.
3. Дашборд `Container Security Overview` после `generate-demo.sh`.
4. Alerting → Alert rules → `BruteForceSuspected`.
5. Корреляцию по `request_id`: скопировать ID из записи `auth-api` и выполнить
   `{service=~"gateway|auth-api"} |= "СКОПИРОВАННЫЙ_ID"`.

## Полезные команды

```bash
./scripts/check-loki.sh
docker --context default compose logs -f auth-api gateway promtail
docker --context default compose restart auth-api
docker --context default compose down
```

Чтобы полностью удалить данные стенда, используется
`docker --context default compose down -v`.
Эта команда удалит тома Loki и Grafana, поэтому выполнять её следует только
после сохранения скриншотов.

## Примечание по безопасности

Promtail получает Docker socket в режиме read-only для обнаружения контейнеров.
Доступ к Docker socket является привилегированным и в промышленной среде должен
быть заменён менее доверенным механизмом сбора или строго изолированным агентом.
Порты API и Grafana привязаны к `127.0.0.1`, а Loki наружу не публикуется.
