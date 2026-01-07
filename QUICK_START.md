# 🚀 Быстрый старт - Telegram бот

## 5 шагов до первого видео

### 1. Создайте бота в Telegram (2 минуты)

```
1. Откройте Telegram
2. Найдите @BotFather
3. Отправьте: /newbot
4. Введите имя: Bitcoin Story Bot
5. Введите username: bitcoin_story_bot
6. Скопируйте токен!
```

### 2. Установите зависимости (3 минуты)

```bash
cd bitcoin_channel_bot
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Настройте API ключи (10-15 минут)

```bash
cp .env.example .env
nano .env
```

Добавьте:
- ✅ **TELEGRAM_BOT_TOKEN** - из шага 1
- ✅ **REDDIT** - https://reddit.com/prefs/apps (БЕСПЛАТНО)
- ✅ **CLAUDE** - https://console.anthropic.com (~$10-20/мес)
- ✅ **ELEVENLABS** - https://elevenlabs.io (БЕСПЛАТНО или $5-22/мес)
- ⚠️ **PEXELS** - https://pexels.com/api (БЕСПЛАТНО, опционально)

### 4. Запустите бота (30 секунд)

```bash
python telegram_bot.py
```

Вы увидите:
```
🤖 Starting Bitcoin Story Bot...
✅ Bot is running!
```

### 5. Создайте видео! (20-40 минут)

```
1. Откройте бота в Telegram
2. Отправьте: /start
3. Нажмите: 🎬 Новое видео
4. Выберите: 📺 YouTube или 📱 Shorts
5. Напишите тему: "Satoshi Nakamoto"
6. Выберите историю из топ-5
7. Подтвердите
8. Ждите уведомления!
```

---

## 📋 Checklist

- [ ] Telegram bot создан
- [ ] Токен бота скопирован
- [ ] Зависимости установлены
- [ ] `.env` файл настроен
- [ ] Все API ключи добавлены
- [ ] Бот запущен
- [ ] Бот отвечает на /start
- [ ] Первое видео создано

---

## 💡 Быстрые команды

### Запуск бота:
```bash
cd bitcoin_channel_bot
source venv/bin/activate
python telegram_bot.py
```

### Остановка бота:
```
Ctrl + C
```

### Перезапуск:
```bash
pkill -f telegram_bot.py
python telegram_bot.py
```

### Логи:
```bash
python telegram_bot.py 2>&1 | tee bot.log
```

---

## 🎯 Популярные темы для первого видео

Попробуйте одну из этих тем:

✨ **Satoshi Nakamoto** - мистика и тайны создателя
🍕 **Bitcoin Pizza Day** - первая покупка за BTC
💎 **Lost Bitcoin** - забытые миллионы
⚡ **Lightning Network** - будущее Bitcoin
🏦 **Mt Gox** - крупнейший криптохак

Или используйте кнопку "⚡ Популярные темы" в боте!

---

## ❓ Проблемы?

### Бот не запускается:
```bash
# Проверьте Python версию (нужна 3.8+)
python3 --version

# Переустановите зависимости
pip install --upgrade -r requirements.txt
```

### Бот не отвечает:
- Проверьте `TELEGRAM_BOT_TOKEN` в `.env`
- Убедитесь, что бот запущен
- Проверьте интернет соединение

### Ошибки API:
- Проверьте все ключи в `.env`
- Убедитесь, что нет лишних пробелов
- Проверьте квоты API сервисов

---

## 📖 Полная документация

Смотрите `README.md` для подробной информации:
- Все функции бота
- Подробные инструкции
- Troubleshooting
- Настройки
- Стоимость

---

## 🎉 Готово!

После успешного запуска:

1. 📱 Откройте вашего бота в Telegram
2. 💬 Отправьте `/start`
3. 🎬 Создайте первое видео
4. 📤 Загрузите на YouTube
5. 🚀 Начните растить канал!

**Удачи!** 🎥

---

*Bitcoin Story Channel - Telegram Bot*
*Создавайте профессиональные видео одним кликом*
