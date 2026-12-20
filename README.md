# EcoPulse - лабораторні з NoSQL

EcoPulse збирає показники лічильників у будівлях. Дані тестові, тож можна спокійно спробувати пошук, звіти та роботу з картою.

- `labs-1-2` - колекції MongoDB, запити на пошук і оновлення, агрегація та тести.
- `labs-3-5` - вебзастосунок на FastAPI. У ньому можна додати будівлю чи пристрій, записати показник і знайти найближчі будівлі на карті.

Код у цих папках збігається з архівами, які я здав у Moodle. Звітів тут немає. Якщо потрібно звірити файли, запусти з кореня `sha256sum -c SUBMISSION.sha256` (на macOS - `shasum -a 256 -c SUBMISSION.sha256`).

## Локальний запуск

Потрібні Python 3.12 і MongoDB 7.0. Приклад використовує Docker для тимчасової MongoDB на `127.0.0.1:27018`. **Переконайтеся, що порт вільний і належить лише новому контейнеру.** Тести фіксують цей порт і очищають колекції у своїх тестових БД. Завантажувач демоданих також очищає колекції у вибраній БД. Не використовуйте робочу чи спільну базу.

```sh
docker run -d --rm --name ecopulse-audit-mongo -p 127.0.0.1:27018:27017 mongo:7.0
docker exec ecopulse-audit-mongo mongosh --quiet --eval 'db.adminCommand({ping: 1})'
```

Дочекайтеся відповіді з `ok: 1`. У корені проєкту:

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r labs-3-5/requirements.txt httpx==0.28.1
(cd labs-1-2 && python -m unittest discover -s tests -v)
(cd labs-3-5 && python -m unittest discover -s tests -v)
```

`httpx` потрібен тестовому клієнту FastAPI; цю залежність зазначено окремо, не змінюючи подані файли. Для тестів геопошуку та валідаторів використовуйте MongoDB, не `mongomock`.

Для демонстрації з синтетичними даними:

```sh
export ECOPULSE_MONGO_URI=mongodb://127.0.0.1:27018
export ECOPULSE_MONGO_DB=ecopulse_demo
(cd labs-1-2 && python main.py)
(cd labs-3-5 && python -m uvicorn app:app --host 127.0.0.1 --port 8010)
```

Вебінтерфейс: <http://127.0.0.1:8010/>. Документація API: <http://127.0.0.1:8010/docs>. Для карти браузер завантажує Leaflet і тайли OpenStreetMap. Це локальна навчальна демонстрація без авторизації: не публікуйте її API в інтернет. Після перевірки зупиніть вебсервер і виконайте `docker stop ecopulse-audit-mongo`.
