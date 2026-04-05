# Автотесты API — задание 2.1 (QA internship)

Проверяются ручки на `https://qa-internship.avito.com` (можно переопределить).

## Требования

- Python **3.11+**
- [Node.js](https://nodejs.org/) (опционально, только для генерации отчёта Allure через `npx`)

## Установка

Из корня проекта:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Запуск тестов

```bash
pytest
```

С подробным выводом:

```bash
pytest -v
```

Другой базовый URL:

```bash
set AVITO_QA_BASE_URL=https://qa-internship.avito.com
pytest
```

или:

```bash
pytest --base-url=https://qa-internship.avito.com
```

Параллельный запуск (после установки зависимостей из `requirements.txt`):

```bash
pytest -n auto
```

### Статус прогона

- **27** тестов ожидаются **passed** на текущем стенде.
- **2** теста помечены **`xfail`**: ожидаемое «правильное» поведение не совпадает со стендом (см. `BUGS.md`).

## Allure

Сохранить результаты:

```bash
pytest --alluredir=allure-results
```

Сгенерировать HTML (при отсутствии локального `allure`):

```bash
npx --yes allure-commandline@2.29.0 generate ./allure-results -o ./allure-report
```

Открыть отчёт: файл `allure-report/index.html` в браузере или команда `allure open` при установленном [Allure Commandline](https://github.com/allure-framework/allure2/releases).

В тестах используются аннотации `@allure.feature`, `@allure.story`, `@allure.title` и `allure.step` (см. `tests/test_create_item.py`, `tests/test_e2e.py`).

## Линтер и форматтер

Установка (один раз):

```bash
pip install ruff black
```

Проверка:

```bash
ruff check qa_api tests
black --check qa_api tests
```

Автоисправление и форматирование:

```bash
ruff check qa_api tests --fix
black qa_api tests
```

Правила заданы в `pyproject.toml` (`[tool.ruff]`, `[tool.black]`).

## Структура репозитория

| Файл / папка | Назначение |
|--------------|------------|
| `TESTCASES.md` | Описание тест-кейсов и трассировка к автотестам |
| `BUGS.md` | Найденные дефекты стенда |
| `qa_api/client.py` | HTTP-клиент и вспомогательные функции |
| `tests/` | Pytest-модули |
| `requirements.txt` | Зависимости для запуска тестов |
| `pytest.ini` | Настройки pytest |

## Postman-коллекция

Исходная коллекция: [postman_collection.json в репозитории Avito](https://github.com/avito-tech/tech-internship/blob/main/Tech%20Internships/QA/QA-trainee-assignment-spring-2026/postman_collection.json).
=======

