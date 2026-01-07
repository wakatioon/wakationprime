# 📚 Полная документация

## Содержание
1. [Архитектура проекта](#архитектура)
2. [Как работает система](#как-работает)
3. [API и настройки](#api-и-настройки)
4. [Пиксельные сцены](#пиксельные-сцены)
5. [Примеры использования](#примеры)
6. [Разработка](#разработка)

---

## Архитектура

### Основные модули

```
bitcoin-video-bot/
├── telegram_bot.py              # Telegram интерфейс
├── enhanced_video_creator.py    # Создание видео + пиксель-арт
├── script_generator_enhanced.py # Генерация документальных скриптов
├── story_analyzer.py            # Анализ историй и тем
└── bitcoin_channel/             # Ядро системы
    ├── story_finder.py          # Поиск историй (Reddit, новости)
    ├── script_generator.py      # Оптимизация скриптов
    ├── voice_generator.py       # ElevenLabs озвучка
    ├── video_creator.py         # MoviePy рендеринг
    └── config.py                # Конфигурация
```

### Поток данных

```
История → Скрипт → Озвучка → Пиксель-арт → Видео
   ↓         ↓         ↓           ↓          ↓
 Reddit   Claude   ElevenLabs   PIL/Draw   MoviePy
```

---

## Как работает система

### 1. Поиск историй (Story Finder)

```python
# story_finder.py
def find_stories(subreddit='Bitcoin', limit=10):
    """
    Парсит Reddit, новости, форумы
    Ищет интересные истории о Bitcoin
    """
    stories = []
    # Reddit API
    # News aggregators
    # Bitcoin forums
    return stories
```

**Источники:**
- Reddit (r/Bitcoin, r/CryptoCurrency)
- Bitcoin Talk Forum
- Новостные агрегаторы

### 2. Генерация скрипта (Script Generator)

```python
# script_generator_enhanced.py
def generate_script(story):
    """
    Использует Claude для создания документального скрипта
    
    Стиль:
    - Документальный тон (BBC/Netflix)
    - Обращения к зрителю
    - [Маркеры сцен] для анимации
    - Драматические паузы
    """
    
    prompt = f"""
    Создай документальный скрипт:
    
    СТИЛЬ:
    - Спокойный, размеренный
    - "Но вы можете спросить..."
    - [Человек за компьютером] ← маркеры сцен
    
    История: {story}
    """
    
    return claude.generate(prompt)
```

**Пример результата:**
```
"22 мая 2010 года. Программист Laszlo был голоден...

[Человек за компьютером заказывает еду]

Но вот что делает это особенным...
Он заплатил 10,000 Bitcoin.

[Bitcoin логотип на экране]

Теперь вы наверняка думаете, ну и что?
Позвольте объяснить..."
```

### 3. Озвучка (Voice Generator)

```python
# voice_generator.py
def generate_voice(script):
    """
    ElevenLabs API с документальными настройками
    """
    
    settings = {
        'stability': 0.65,        # Спокойная подача
        'similarity_boost': 0.80, # Естественность
        'style': 0.30,            # Нейтральный тон
        'voice_id': 'Adam'        # Документальный голос
    }
    
    return elevenlabs.generate(script, settings)
```

### 4. Пиксельные сцены (Pixel Art Generator)

```python
# enhanced_video_creator.py
class PixelArtGenerator:
    def extract_scenes(self, script):
        """
        1. Ищет [маркеры] в тексте
        2. Если нет - просит Claude извлечь ключевые моменты
        3. Создает список сцен
        """
        
        scenes = re.findall(r'\[(.*?)\]', script)
        return scenes
    
    def create_pixel_scene(self, description):
        """
        Создает пиксель-арт сцену
        
        Типы:
        - computer: Человек за компьютером
        - bitcoin: Bitcoin символ
        - police: Полицейский участок
        - money: Деньги на столе
        - person: Стоящий человек
        - exchange: Торговый экран
        - laptop: Ноутбук
        """
        
        img = Image.new('RGB', (1920, 1080), 'black')
        
        if 'computer' in description:
            self.draw_computer_scene(img)
        elif 'bitcoin' in description:
            self.draw_bitcoin_scene(img)
        # ... и т.д.
        
        return img
```

**Технические детали:**
- Размер пикселя: 20-40px
- Цвета: 3-4 на сцену
- Фон: Всегда черный
- Стиль: 8-bit (NES/Tetris)
- Анимация: Легкий zoom эффект

### 5. Рендеринг видео (Video Creator)

```python
# enhanced_video_creator.py
def create_video(script, audio, scenes):
    """
    MoviePy композиция:
    1. Создает клипы из пиксельных сцен
    2. Добавляет zoom анимацию
    3. Синхронизирует с аудио
    4. Добавляет субтитры
    5. Рендерит финальное видео
    """
    
    clips = []
    for scene in scenes:
        # Создать пиксельную картинку
        img = create_pixel_scene(scene)
        
        # Добавить zoom эффект
        clip = add_zoom_animation(img, duration=8)
        clips.append(clip)
    
    # Соединить с crossfade
    video = concatenate(clips, transition='crossfade')
    
    # Добавить аудио
    video = video.set_audio(audio)
    
    # Добавить субтитры
    video = add_subtitles(video, srt_file)
    
    # Рендер
    video.write_videofile('output.mp4')
```

---

## API и настройки

### Anthropic Claude

**Назначение:** Генерация скриптов, анализ историй

```python
ANTHROPIC_API_KEY = 'sk-ant-...'
MODEL = 'claude-sonnet-4-20250514'
```

**Использование:**
```python
client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

message = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=16000,
    messages=[{"role": "user", "content": prompt}]
)
```

**Стоимость:**
- Input: $3 / 1M tokens
- Output: $15 / 1M tokens
- ~$0.30 на полный скрипт

### ElevenLabs

**Назначение:** Профессиональная озвучка

```python
ELEVENLABS_API_KEY = '...'
VOICE_ID = 'pNInz6obpgDQGcFmaJgB'  # Adam
```

**Голоса для документального стиля:**
- **Adam** (pNInz6obpgDQGcFmaJgB) - Рекомендуется
- **Josh** (TxGEqnHWrfWFTfGW9XjX) - Глубокий, серьезный
- **Antoni** (ErXwobaYiN019PkySvjV) - Профессиональный

**Настройки:**
```python
VOICE_SETTINGS = {
    'stability': 0.65,         # 0-1, выше = спокойнее
    'similarity_boost': 0.80,  # 0-1, выше = естественнее
    'style': 0.30,             # 0-1, ниже = нейтральнее
    'use_speaker_boost': True
}
```

**Стоимость:**
- ~$0.30 / 1000 символов
- Полное видео (2000 слов): ~$0.50-1.50

---

## Пиксельные сцены

### Доступные типы

#### 1. Computer Scene
```python
def draw_computer_scene(self):
    """
    Человек за компьютером
    
    Элементы:
    - Стол (коричневый)
    - Монитор (серый)
    - Человек (сидит, печатает)
    - Клавиатура
    """
```

**Использование:**
- "Программист работал..."
- "Человек за компьютером..."
- "Печатал код..."

#### 2. Bitcoin Scene
```python
def draw_bitcoin_scene(self):
    """
    Bitcoin символ
    
    Элементы:
    - ₿ символ (оранжевый)
    - Круги вокруг
    - Линии (эффект свечения)
    """
```

**Использование:**
- "Bitcoin на экране..."
- "Криптовалюта появилась..."
- "BTC график..."

#### 3. Police Scene
```python
def draw_police_scene(self):
    """
    Полицейский участок
    
    Элементы:
    - Стол офицера
    - Полицейский
    - Гражданское лицо
    - Бумага (заявление)
    """
```

**Использование:**
- "Пришел в полицию..."
- "Подал заявление..."
- "Офицер записал..."

#### 4. Money Scene
```python
def draw_money_scene(self):
    """
    Деньги на столе
    
    Элементы:
    - Купюры (зеленые)
    - $ знаки
    - Разбросаны хаотично
    """
```

**Использование:**
- "Деньги лежали..."
- "Миллионы долларов..."
- "Наличные на столе..."

### Добавление новой сцены

```python
# В enhanced_video_creator.py

def draw_new_scene(self, draw, width, height):
    """Добавить вашу сцену"""
    
    # Определите элементы
    element_x = width // 2
    element_y = height // 2
    
    # Нарисуйте пиксели
    self._draw_pixel_rect(
        draw,
        x=element_x,
        y=element_y,
        width=100,
        height=100,
        color=(255, 0, 0)  # RGB
    )
    
    return draw

# Добавьте в create_pixel_scene()
if 'new_keyword' in prompt.lower():
    return self.draw_new_scene(...)
```

---

## Примеры использования

### Пример 1: Создать видео через CLI

```bash
python main.py --story-id 1 --format youtube
```

### Пример 2: Создать тест

```bash
python main.py --test
```

### Пример 3: Через Telegram

```python
# Пользователь:
/start
🧪 Тест (15 сек)
Подтвердить

# Бот:
📊 Статус: Генерирую скрипт... 10%
📊 Статус: Озвучиваю... 30%
📊 Статус: Создаю анимацию... 50%
📊 Статус: Рендерю видео... 70%
✅ Готово!

[Видео 15 секунд]

📊 Анализ:
✅ Пиксельная анимация: Работает
✅ Голос: Документальный стиль
✅ Субтитры: Синхронизированы
```

### Пример 4: Программное использование

```python
from bitcoin_channel import VideoCreator

# Создать видео
creator = VideoCreator()

# Загрузить историю
story = {
    'title': 'Bitcoin Pizza Day',
    'content': '...',
    'url': '...'
}

# Генерация
script = creator.generate_script(story)
audio = creator.generate_voice(script)
scenes = creator.extract_scenes(script)
video = creator.create_video(script, audio, scenes)

print(f"✅ Видео создано: {video}")
```

---

## Разработка

### Установка для разработки

```bash
git clone https://github.com/username/bitcoin-video-bot.git
cd bitcoin-video-bot

# Создать виртуальное окружение
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Установить в dev режиме
pip install -e .
pip install -r requirements-dev.txt
```

### Запуск тестов

```bash
pytest tests/
```

### Структура тестов

```
tests/
├── test_script_generator.py
├── test_voice_generator.py
├── test_pixel_art.py
└── test_video_creator.py
```

### Добавление функционала

1. **Создайте ветку**
```bash
git checkout -b feature/new-feature
```

2. **Напишите код**
```python
# Ваш новый модуль
```

3. **Добавьте тесты**
```python
def test_new_feature():
    assert new_feature() == expected
```

4. **Коммит и PR**
```bash
git commit -am "Add new feature"
git push origin feature/new-feature
```

### Code Style

```bash
# Форматирование
black .

# Проверка
flake8 .

# Type checking
mypy .
```

---

## 🔧 Troubleshooting

### Проблема: Видео не создается

**Причины:**
1. Нет FFmpeg
2. Неверные API ключи
3. Нет места на диске

**Решение:**
```bash
# Проверить FFmpeg
ffmpeg -version

# Проверить API ключи
python -c "import os; print(os.getenv('ANTHROPIC_API_KEY'))"

# Проверить место
df -h
```

### Проблема: Плохая озвучка

**Решение:**
```python
# Попробуйте другой голос
VOICE_ID = 'TxGEqnHWrfWFTfGW9XjX'  # Josh

# Или настройки
VOICE_STABILITY = 0.70  # Выше = спокойнее
```

### Проблема: Сцены не соответствуют

**Решение:**
```python
# Проверьте маркеры в скрипте
import re
with open('script.txt') as f:
    markers = re.findall(r'\[(.*?)\]', f.read())
    print(markers)
```

---

## 📞 Поддержка

- **GitHub Issues**: Сообщайте о багах
- **Discussions**: Задавайте вопросы
- **Pull Requests**: Вносите улучшения

**Документация обновляется регулярно!**
