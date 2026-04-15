# 🚀 Автотесты для REST API Яндекс.Диска

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![Pytest](https://img.shields.io/badge/Pytest-8.0-green.svg)](https://docs.pytest.org/)

Профессиональный набор автотестов для проверки операций REST API Яндекс.Диска. Проект покрывает все основные эндпоинты: ресурсы, публичные ссылки, корзину и асинхронные операции.

## 🔧 Быстрый старт

1. Клонируйте репозиторий.
2. Установите зависимости: `pip install -r requirements.txt`
3. Получите OAuth-токен через [Полигон](https://yandex.ru/dev/disk/poligon/).
4. Создайте файл `.env` и добавьте `YANDEX_DISK_OAUTH_TOKEN=ваш_токен`.
5. Запустите тесты: `pytest`

## 📊 Покрытие API

- `GET /v1/disk` – информация о Диске
- `GET/PUT/DELETE /v1/disk/resources` – работа с ресурсами
- `POST /v1/disk/resources/copy` – копирование
- `POST /v1/disk/resources/move` – перемещение
- `GET /v1/disk/resources/files` – список файлов
- `GET /v1/disk/resources/last-uploaded` – последние загруженные
- `GET /v1/disk/resources/upload` – ссылка для загрузки
- `GET /v1/disk/resources/download` – ссылка для скачивания
- `PUT /v1/disk/resources/publish` / `unpublish` – публикация
- `GET /v1/disk/public/resources` – публичные ресурсы
- `POST /v1/disk/public/resources/save-to-disk` – сохранение публичного
- `GET/DELETE /v1/disk/trash/resources` – корзина
- `PUT /v1/disk/trash/resources/restore` – восстановление
- `GET /v1/disk/operations/{id}` – статус операции

## 📁 Структура

- `config/` – конфигурация
- `api/` – клиент API
- `utils/` – хелперы и логгер
- `tests/` – тесты

## 🧪 Запуск тестов

```bash
pytest -v