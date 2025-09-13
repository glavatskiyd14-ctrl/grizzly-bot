# GrizzlySMS Telegram Bot

## Установка локально
1. Установите Python 3.10+
2. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```
3. Создайте файл `.env`:
   ```
   TG_BOT_TOKEN=ваш_токен
   GRIZZLY_API_KEY=ваш_ключ
   GRIZZLY_BASE_URL=https://grizzlysms.com/api
   ```
4. Запустите:
   ```bash
   python bot.py
   ```

## Деплой на Railway
- Загрузите проект в GitHub
- Подключите к Railway
- В Variables добавьте TG_BOT_TOKEN, GRIZZLY_API_KEY, GRIZZLY_BASE_URL
- Railway сам запустит бота
