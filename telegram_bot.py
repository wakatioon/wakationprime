"""
Bitcoin Story Channel - Telegram Bot
Full automation through Telegram interface
"""

import os
import sys
import json
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, 
    MessageHandler, filters, ContextTypes, ConversationHandler
)

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import our existing modules
from bitcoin_channel import config
from bitcoin_channel.story_finder import StoryFinder
from bitcoin_channel.script_generator import ScriptGenerator
from bitcoin_channel.voice_generator import VoiceGenerator
from bitcoin_channel.video_creator import VideoCreator

# Conversation states
(WAITING_TOPIC, CHOOSING_STORY, CONFIRMING_STORY, 
 CHOOSING_FORMAT, GENERATING_VIDEO) = range(5)

# Data directory
DATA_DIR = Path("bot_data")
DATA_DIR.mkdir(exist_ok=True)

class VideoQueue:
    """Manages video generation queue"""
    
    def __init__(self):
        self.queue_file = DATA_DIR / "queue.json"
        self.queue = self.load_queue()
    
    def load_queue(self) -> List[Dict]:
        if self.queue_file.exists():
            with open(self.queue_file, 'r') as f:
                return json.load(f)
        return []
    
    def save_queue(self):
        with open(self.queue_file, 'w') as f:
            json.dump(self.queue, f, indent=2)
    
    def add(self, user_id: int, video_data: Dict):
        video_data['user_id'] = user_id
        video_data['status'] = 'queued'
        video_data['progress'] = 0
        video_data['created_at'] = datetime.now().isoformat()
        self.queue.append(video_data)
        self.save_queue()
    
    def get_user_videos(self, user_id: int) -> List[Dict]:
        return [v for v in self.queue if v['user_id'] == user_id]
    
    def get_active_video(self, user_id: int) -> Optional[Dict]:
        videos = [v for v in self.queue 
                 if v['user_id'] == user_id 
                 and v['status'] in ['queued', 'generating']]
        return videos[0] if videos else None
    
    def update_status(self, video_id: str, status: str, progress: int = None):
        for video in self.queue:
            if video.get('id') == video_id:
                video['status'] = status
                if progress is not None:
                    video['progress'] = progress
                self.save_queue()
                break
    
    def remove(self, video_id: str):
        self.queue = [v for v in self.queue if v.get('id') != video_id]
        self.save_queue()

# Global queue
video_queue = VideoQueue()

class BitcoinBot:
    """Main bot class"""
    
    def __init__(self, token: str):
        self.token = token
        self.app = Application.builder().token(token).build()
        self.setup_handlers()
    
    def setup_handlers(self):
        """Setup all command and callback handlers"""
        
        # Main conversation handler
        conv_handler = ConversationHandler(
            entry_points=[
                CommandHandler('start', self.start),
                CallbackQueryHandler(self.new_video, pattern='^new_video$')
            ],
            states={
                CHOOSING_FORMAT: [
                    CallbackQueryHandler(self.choose_format, pattern='^format_')
                ],
                WAITING_TOPIC: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, self.receive_topic)
                ],
                CHOOSING_STORY: [
                    CallbackQueryHandler(self.choose_story, pattern='^story_'),
                    CallbackQueryHandler(self.new_video, pattern='^back_to_menu$')
                ],
                CONFIRMING_STORY: [
                    CallbackQueryHandler(self.confirm_story, pattern='^confirm_'),
                    CallbackQueryHandler(self.back_to_stories, pattern='^back_stories$')
                ],
            },
            fallbacks=[
                CommandHandler('cancel', self.cancel),
                CommandHandler('start', self.start)
            ],
            allow_reentry=True
        )
        
        self.app.add_handler(conv_handler)
        
        # Other handlers
        self.app.add_handler(CallbackQueryHandler(self.show_queue, pattern='^queue$'))
        self.app.add_handler(CallbackQueryHandler(self.show_history, pattern='^history$'))
        self.app.add_handler(CallbackQueryHandler(self.show_settings, pattern='^settings$'))
        self.app.add_handler(CallbackQueryHandler(self.test_video, pattern='^test_video$'))
        self.app.add_handler(CallbackQueryHandler(self.test_confirm, pattern='^test_confirm$'))
        self.app.add_handler(CallbackQueryHandler(self.cancel_video, pattern='^cancel_video_'))
        self.app.add_handler(CallbackQueryHandler(self.download_video, pattern='^download_'))
        self.app.add_handler(CallbackQueryHandler(self.quick_topics, pattern='^quick_topics$'))
        self.app.add_handler(CallbackQueryHandler(self.quick_topic, pattern='^quick_'))
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Start command - show main menu"""
        user = update.effective_user
        
        # Check for active video
        active = video_queue.get_active_video(user.id)
        
        keyboard = [
            [InlineKeyboardButton("🎬 Новое видео", callback_data='new_video')],
            [InlineKeyboardButton("🧪 Тест (15 сек)", callback_data='test_video')],
            [InlineKeyboardButton("⚡ Популярные темы", callback_data='quick_topics')],
        ]
        
        if active:
            queue_text = f"📹 Генерация ({active['progress']}%)"
            keyboard.insert(1, [InlineKeyboardButton(queue_text, callback_data='queue')])
        
        keyboard.extend([
            [InlineKeyboardButton("📚 История видео", callback_data='history')],
            [InlineKeyboardButton("⚙️ Настройки", callback_data='settings')],
        ])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        message = (
            f"👋 Привет, {user.first_name}!\n\n"
            "🎬 <b>Bitcoin Story Channel Bot</b>\n\n"
            "Я помогу создать профессиональное видео о Bitcoin:\n"
            "• 🔍 Найду интересные истории\n"
            "• ✍️ Создам увлекательный сценарий\n"
            "• 🎙️ Озвучу профессиональным голосом\n"
            "• 🎥 Сделаю видео с субтитрами\n\n"
            "Выберите действие:"
        )
        
        if update.callback_query:
            await update.callback_query.edit_message_text(
                message, 
                reply_markup=reply_markup,
                parse_mode='HTML'
            )
        else:
            await update.message.reply_text(
                message, 
                reply_markup=reply_markup,
                parse_mode='HTML'
            )
        
        return ConversationHandler.END
    
    async def new_video(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Start new video creation"""
        query = update.callback_query
        await query.answer()
        
        keyboard = [
            [InlineKeyboardButton("📺 YouTube (10-15 мин)", callback_data='format_youtube')],
            [InlineKeyboardButton("📱 Shorts/TikTok (30 сек)", callback_data='format_short')],
            [InlineKeyboardButton("« Назад", callback_data='back_to_menu')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "🎬 <b>Выберите формат видео:</b>\n\n"
            "📺 <b>YouTube</b> - полное видео 10-15 минут\n"
            "   Детальная история с контекстом\n\n"
            "📱 <b>Shorts/TikTok</b> - вертикальное видео 30 сек\n"
            "   Самый драматичный момент истории\n",
            reply_markup=reply_markup,
            parse_mode='HTML'
        )
        
        return CHOOSING_FORMAT
    
    async def choose_format(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """User chose video format"""
        query = update.callback_query
        await query.answer()
        
        format_type = query.data.replace('format_', '')
        context.user_data['format'] = format_type
        
        format_name = "YouTube (10-15 минут)" if format_type == 'youtube' else "Shorts/TikTok (30 секунд)"
        
        keyboard = [[InlineKeyboardButton("« Назад", callback_data='new_video')]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            f"✅ Формат: <b>{format_name}</b>\n\n"
            "📝 <b>Напишите тему для видео</b>\n\n"
            "Примеры:\n"
            "• Satoshi Nakamoto mystery\n"
            "• Bitcoin Pizza Day\n"
            "• Mt Gox hack\n"
            "• Lightning Network\n"
            "• Bitcoin in El Salvador\n\n"
            "Или опишите свою тему:",
            reply_markup=reply_markup,
            parse_mode='HTML'
        )
        
        return WAITING_TOPIC
    
    async def receive_topic(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Receive topic from user and search stories"""
        topic = update.message.text
        context.user_data['topic'] = topic
        
        # Show searching message
        msg = await update.message.reply_text(
            "🔍 <b>Ищу истории по теме...</b>\n\n"
            f"Тема: <i>{topic}</i>\n\n"
            "⏳ Это займет 30-60 секунд...",
            parse_mode='HTML'
        )
        
        try:
            # Search for stories
            finder = StoryFinder()
            stories = await self.search_stories(topic)
            
            if not stories:
                await msg.edit_text(
                    "❌ <b>Истории не найдены</b>\n\n"
                    "Попробуйте другую тему или используйте:\n"
                    "• Более общие термины\n"
                    "• Английский язык\n"
                    "• Известные события\n\n"
                    "Напишите новую тему:",
                    parse_mode='HTML'
                )
                return WAITING_TOPIC
            
            # Store stories
            context.user_data['stories'] = stories[:5]
            
            # Create keyboard with story options
            keyboard = []
            for i, story in enumerate(stories[:5]):
                title = story['title'][:60] + "..." if len(story['title']) > 60 else story['title']
                keyboard.append([
                    InlineKeyboardButton(f"{i+1}. {title}", callback_data=f'story_{i}')
                ])
            keyboard.append([InlineKeyboardButton("« Назад", callback_data='new_video')])
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            stories_text = f"✅ <b>Найдено {len(stories)} историй</b>\n\n"
            stories_text += f"Тема: <i>{topic}</i>\n\n"
            stories_text += "Выберите историю:\n"
            
            await msg.edit_text(
                stories_text,
                reply_markup=reply_markup,
                parse_mode='HTML'
            )
            
            return CHOOSING_STORY
            
        except Exception as e:
            await msg.edit_text(
                f"❌ <b>Ошибка при поиске</b>\n\n"
                f"Ошибка: {str(e)}\n\n"
                "Попробуйте еще раз:",
                parse_mode='HTML'
            )
            return WAITING_TOPIC
    
    async def search_stories(self, topic: str) -> List[Dict]:
        """Search for stories on given topic"""
        # This would call your story finder
        # For now, return mock data
        finder = StoryFinder()
        
        # Add topic to search keywords temporarily
        original_keywords = config.SEARCH_KEYWORDS.copy()
        config.SEARCH_KEYWORDS = [topic] + original_keywords[:2]
        
        try:
            # Search Reddit
            stories = finder.search_reddit_stories(limit=20)
            
            # Add curated if topic matches
            if any(kw in topic.lower() for kw in ['satoshi', 'nakamoto', 'pizza', 'finney']):
                stories.extend(finder.curated_bitcoin_stories())
            
            # Rank stories
            ranked = finder.rank_stories(stories)
            
            return ranked[:5]
            
        finally:
            config.SEARCH_KEYWORDS = original_keywords
    
    async def choose_story(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """User chose a story"""
        query = update.callback_query
        await query.answer()
        
        story_idx = int(query.data.replace('story_', ''))
        story = context.user_data['stories'][story_idx]
        context.user_data['selected_story'] = story
        
        # Create preview
        preview = story['content'][:500] + "..." if len(story['content']) > 500 else story['content']
        
        keyboard = [
            [InlineKeyboardButton("✅ Подтвердить", callback_data='confirm_yes')],
            [InlineKeyboardButton("« К выбору историй", callback_data='back_stories')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        format_type = context.user_data.get('format', 'youtube')
        duration = "10-15 минут" if format_type == 'youtube' else "30 секунд"
        
        await query.edit_message_text(
            f"📖 <b>{story['title']}</b>\n\n"
            f"<i>Краткое содержание:</i>\n{preview}\n\n"
            f"🎬 Формат: {duration}\n"
            f"📊 Рейтинг: {story.get('ranking_score', 0):.0f}\n"
            f"🔗 Источник: {story.get('source', 'unknown')}\n\n"
            "Создать видео на основе этой истории?",
            reply_markup=reply_markup,
            parse_mode='HTML'
        )
        
        return CONFIRMING_STORY
    
    async def back_to_stories(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Go back to story selection"""
        query = update.callback_query
        await query.answer()
        
        stories = context.user_data['stories']
        topic = context.user_data['topic']
        
        keyboard = []
        for i, story in enumerate(stories):
            title = story['title'][:60] + "..." if len(story['title']) > 60 else story['title']
            keyboard.append([
                InlineKeyboardButton(f"{i+1}. {title}", callback_data=f'story_{i}')
            ])
        keyboard.append([InlineKeyboardButton("« Назад", callback_data='new_video')])
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            f"✅ <b>Найдено {len(stories)} историй</b>\n\n"
            f"Тема: <i>{topic}</i>\n\n"
            "Выберите историю:",
            reply_markup=reply_markup,
            parse_mode='HTML'
        )
        
        return CHOOSING_STORY
    
    async def confirm_story(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """User confirmed story - start video generation"""
        query = update.callback_query
        await query.answer()
        
        story = context.user_data['selected_story']
        format_type = context.user_data['format']
        user_id = update.effective_user.id
        
        # Create video ID
        video_id = f"{user_id}_{int(datetime.now().timestamp())}"
        
        # Add to queue
        video_data = {
            'id': video_id,
            'story': story,
            'format': format_type,
            'topic': context.user_data['topic']
        }
        video_queue.add(user_id, video_data)
        
        await query.edit_message_text(
            "🎬 <b>Запущена генерация видео!</b>\n\n"
            f"📖 История: {story['title'][:50]}...\n"
            f"🎥 Формат: {'YouTube' if format_type == 'youtube' else 'Shorts/TikTok'}\n\n"
            "⏳ <b>Примерное время:</b>\n"
            "• Генерация скрипта: 1-2 мин\n"
            "• Озвучка: 2-3 мин\n"
            "• Рендер видео: 10-30 мин\n\n"
            "📬 Я отправлю уведомление когда видео будет готово!\n\n"
            "Используйте /start для возврата в меню",
            parse_mode='HTML'
        )
        
        # Start generation in background
        asyncio.create_task(self.generate_video(user_id, video_id, context))
        
        return ConversationHandler.END
    
    async def generate_video(self, user_id: int, video_id: str, context: ContextTypes.DEFAULT_TYPE):
        """Generate video in background"""
        try:
            video_data = None
            for v in video_queue.queue:
                if v['id'] == video_id:
                    video_data = v
                    break
            
            if not video_data:
                return
            
            story = video_data['story']
            format_type = video_data['format']
            
            # Update status
            video_queue.update_status(video_id, 'generating', 10)
            
            # Send progress update
            await context.bot.send_message(
                user_id,
                "⏳ <b>Генерирую скрипт...</b>\n\n"
                f"Прогресс: 10% ▓░░░░░░░░░",
                parse_mode='HTML'
            )
            
            # Step 1: Generate script
            generator = ScriptGenerator()
            
            # Adjust target length based on format
            if format_type == 'short':
                config.TARGET_WORDS_MIN = 80  # ~30 seconds
                config.TARGET_WORDS_MAX = 100
            else:
                config.TARGET_WORDS_MIN = 1500  # ~10 minutes
                config.TARGET_WORDS_MAX = 2250  # ~15 minutes
            
            script = generator.generate_script(story)
            script_file = f"scripts/{video_id}.txt"
            Path("scripts").mkdir(exist_ok=True)
            with open(script_file, 'w') as f:
                f.write(script)
            
            video_queue.update_status(video_id, 'generating', 30)
            
            await context.bot.send_message(
                user_id,
                "🎙️ <b>Создаю озвучку...</b>\n\n"
                f"Прогресс: 30% ▓▓▓░░░░░░░",
                parse_mode='HTML'
            )
            
            # Step 2: Generate voiceover
            voice_gen = VoiceGenerator()
            audio_file = f"audio/{video_id}.mp3"
            Path("audio").mkdir(exist_ok=True)
            
            audio_result = voice_gen.generate_audio(script, audio_file)
            
            if not audio_result[0]:
                raise Exception("Voice generation failed")
            
            # Generate subtitles
            duration = audio_result[1]
            subtitles = voice_gen.generate_subtitle_timestamps(script, duration)
            srt_file = audio_file.replace('.mp3', '.srt')
            voice_gen.save_subtitles(subtitles, audio_file)
            
            video_queue.update_status(video_id, 'generating', 50)
            
            await context.bot.send_message(
                user_id,
                "🎬 <b>Рендер видео...</b>\n\n"
                f"Прогресс: 50% ▓▓▓▓▓░░░░░\n\n"
                "⏳ Это займет 10-30 минут...",
                parse_mode='HTML'
            )
            
            # Step 3: Create video
            video_creator = VideoCreator()
            
            # Adjust settings for shorts
            if format_type == 'short':
                config.VIDEO_WIDTH = 1080
                config.VIDEO_HEIGHT = 1920  # Vertical
                config.SUBTITLE_FONTSIZE = 80
            
            # Get stock footage
            stock_clips = video_creator.get_stock_footage(duration)
            
            # Create background
            background = video_creator.create_background_video(duration, stock_clips)
            
            video_queue.update_status(video_id, 'generating', 70)
            
            # Load audio and subtitles
            audio = video_creator.load_audio(audio_file)
            subs = video_creator.load_subtitles(srt_file)
            
            # Create subtitle clips
            subtitle_clips = video_creator.create_subtitle_clips(subs)
            
            video_queue.update_status(video_id, 'generating', 85)
            
            # Render final video
            output_file = f"videos/{video_id}.mp4"
            Path("videos").mkdir(exist_ok=True)
            
            final_video = video_creator.compose_final_video(
                background, audio, subtitle_clips, output_file
            )
            
            # Update status to completed
            video_queue.update_status(video_id, 'completed', 100)
            
            # Send completion message with video
            duration_min = duration / 60
            file_size = os.path.getsize(output_file) / (1024 * 1024)
            
            await context.bot.send_message(
                user_id,
                "✅ <b>Видео готово!</b>\n\n"
                f"📖 {story['title'][:50]}...\n"
                f"⏱️ Длительность: {duration_min:.1f} минут\n"
                f"💾 Размер: {file_size:.1f} MB\n\n"
                "📥 Отправляю видео...",
                parse_mode='HTML'
            )
            
            # Send video file
            with open(output_file, 'rb') as video_file:
                await context.bot.send_video(
                    user_id,
                    video_file,
                    caption=f"🎬 {story['title']}\n\n"
                            f"Создано: {datetime.now().strftime('%d.%m.%Y %H:%M')}",
                    supports_streaming=True
                )
            
        except Exception as e:
            video_queue.update_status(video_id, 'failed', 0)
            await context.bot.send_message(
                user_id,
                f"❌ <b>Ошибка при генерации видео</b>\n\n"
                f"Ошибка: {str(e)}\n\n"
                "Попробуйте создать видео заново.",
                parse_mode='HTML'
            )
    
    async def test_video(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Generate a 15-second test video"""
        query = update.callback_query
        await query.answer()
        
        keyboard = [
            [InlineKeyboardButton("✅ Да, создать тест", callback_data='test_confirm')],
            [InlineKeyboardButton("« Назад", callback_data='back_to_menu')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "🧪 <b>Тестовое видео (15 секунд)</b>\n\n"
            "Это создаст короткое тестовое видео чтобы проверить:\n"
            "• ✅ Пиксельную анимацию\n"
            "• ✅ Озвучку\n"
            "• ✅ Субтитры\n"
            "• ✅ Качество рендера\n\n"
            "Бот возьмет случайную Bitcoin историю и создаст 15-секундный отрывок.\n\n"
            "⏱️ <b>Время создания:</b> ~2-3 минуты\n"
            "💰 <b>Стоимость:</b> ~$0.10-0.15\n\n"
            "Создать тестовое видео?",
            reply_markup=reply_markup,
            parse_mode='HTML'
        )
    
    async def test_confirm(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Confirm and start test video generation"""
        query = update.callback_query
        await query.answer()
        
        user_id = update.effective_user.id
        
        # Pick random test story
        test_stories = [
            {
                'title': 'Bitcoin Pizza Day - Test',
                'content': '''On May 22, 2010, programmer Laszlo Hanyecz made history. He purchased two pizzas for 10,000 BTC - worth about $41 at the time. Today? That's worth over $600 million. But here's what most people don't know... Laszlo wasn't disappointed. He understood that for Bitcoin to have value, people needed to actually use it. This wasn't a mistake - it was a revolution.''',
                'url': 'https://bitcointalk.org/index.php?topic=137.0',
                'source': 'test',
                'ranking_score': 9999
            },
            {
                'title': 'Satoshi Nakamoto Mystery - Test',
                'content': '''Who is Satoshi Nakamoto? In 2008, someone using this name published the Bitcoin whitepaper. Then in 2010, Satoshi vanished. But wait - there's more to this story. One million Bitcoin, untouched since 2009. Worth billions today. Satoshi used Tor, avoided personal details, and disappeared completely. Was it one person? A group? Someone we already know? The mystery deepens every day.''',
                'url': 'https://bitcoin.org/bitcoin.pdf',
                'source': 'test',
                'ranking_score': 9999
            },
            {
                'title': 'Lost Bitcoin Fortune - Test',
                'content': '''Imagine this: You throw away a hard drive. Years later, you realize it contained 7,500 Bitcoin. That's exactly what happened to James Howells in 2013. Today, that Bitcoin is worth over $500 million. But here's where it gets crazy... The hard drive is buried in a landfill in Wales. James has been trying to excavate it for years. The local council won't let him. Half a billion dollars, buried in trash.''',
                'url': 'https://example.com/lost-bitcoin',
                'source': 'test',
                'ranking_score': 9999
            }
        ]
        
        import random
        story = random.choice(test_stories)
        
        # Create video ID
        video_id = f"{user_id}_test_{int(datetime.now().timestamp())}"
        
        # Add to queue
        video_data = {
            'id': video_id,
            'story': story,
            'format': 'test',
            'topic': 'Test Video (15 seconds)'
        }
        video_queue.add(user_id, video_data)
        
        await query.edit_message_text(
            "🧪 <b>Запущена генерация тестового видео!</b>\n\n"
            f"📖 История: {story['title']}\n"
            "⏱️ Длина: 15 секунд\n\n"
            "⏳ <b>Этапы:</b>\n"
            "• Генерация короткого скрипта: 30 сек\n"
            "• Озвучка: 30 сек\n"
            "• Создание пиксельной анимации: 1 мин\n"
            "• Рендер видео: 30-60 сек\n\n"
            "📬 Я отправлю видео через ~2-3 минуты!\n\n"
            "Используйте /start для возврата в меню",
            parse_mode='HTML'
        )
        
        # Start generation in background
        asyncio.create_task(self.generate_test_video(user_id, video_id, context))
        
        return ConversationHandler.END
    
    async def generate_test_video(self, user_id: int, video_id: str, context: ContextTypes.DEFAULT_TYPE):
        """Generate 15-second test video"""
        try:
            video_data = None
            for v in video_queue.queue:
                if v['id'] == video_id:
                    video_data = v
                    break
            
            if not video_data:
                return
            
            story = video_data['story']
            
            # Update status
            video_queue.update_status(video_id, 'generating', 10)
            
            await context.bot.send_message(
                user_id,
                "⏳ <b>Генерирую тестовый скрипт...</b>\n\n"
                f"Прогресс: 10% ▓░░░░░░░░░",
                parse_mode='HTML'
            )
            
            # Step 1: Generate SHORT script with story analysis
            from story_analyzer import analyze_and_prepare_story
            
            print("   Analyzing story and generating enhanced script...")
            
            test_script_prompt = f"""Create a VERY SHORT 15-second (40 words max) dramatic intro for this story.
Make it intriguing and hook the viewer.

Story: {story['title']}
Content: {story['content'][:500]}

Write ONLY the 40-word script, nothing else. Make it dramatic and engaging."""

            client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
            message = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=200,
                messages=[{"role": "user", "content": test_script_prompt}]
            )
            
            script = message.content[0].text.strip()
            
            # Analyze the story for tone and scenes
            analysis_package = analyze_and_prepare_story(story, script)
            
            # Use enhanced script
            enhanced_script = analysis_package['enhanced_script']
            voice_settings = analysis_package['voice_settings']
            visual_scenes = analysis_package['visual_scenes']
            tone = analysis_package['tone_analysis']
            
            print(f"   Story tone: {tone.get('primary_tone', 'documentary')}")
            print(f"   Narrative style: {tone.get('narrative_style', 'storytelling')}")
            
            # Save script
            script_file = f"scripts/test_{video_id}.txt"
            Path("scripts").mkdir(exist_ok=True)
            with open(script_file, 'w') as f:
                f.write(enhanced_script)
            
            video_queue.update_status(video_id, 'generating', 30)
            
            await context.bot.send_message(
                user_id,
                "🎙️ <b>Создаю озвучку...</b>\n\n"
                f"Прогресс: 30% ▓▓▓░░░░░░░\n\n"
                f"Тон: {tone.get('primary_tone', 'documentary')}",
                parse_mode='HTML'
            )
            
            # Step 2: Generate voiceover with adaptive settings
            voice_gen = VoiceGenerator()
            audio_file = f"audio/test_{video_id}.mp3"
            Path("audio").mkdir(exist_ok=True)
            
            audio_result = voice_gen.generate_audio(
                enhanced_script, 
                audio_file,
                voice_settings=voice_settings  # Use adaptive settings
            )
            
            if not audio_result[0]:
                raise Exception("Voice generation failed")
            
            duration = audio_result[1]
            
            # Generate subtitles
            subtitles = voice_gen.generate_subtitle_timestamps(script, duration)
            srt_file = audio_file.replace('.mp3', '.srt')
            voice_gen.save_subtitles(subtitles, audio_file)
            
            video_queue.update_status(video_id, 'generating', 50)
            
            await context.bot.send_message(
                user_id,
                "🎨 <b>Создаю пиксельную анимацию...</b>\n\n"
                f"Прогресс: 50% ▓▓▓▓▓░░░░░",
                parse_mode='HTML'
            )
            
            # Step 3: Create pixel art scenes
            from enhanced_video_creator import EnhancedVideoCreator
            
            video_creator = EnhancedVideoCreator()
            
            video_queue.update_status(video_id, 'generating', 70)
            
            await context.bot.send_message(
                user_id,
                "🎬 <b>Рендер видео...</b>\n\n"
                f"Прогресс: 70% ▓▓▓▓▓▓▓░░░",
                parse_mode='HTML'
            )
            
            # Step 4: Render video with analyzed scenes
            output_file = f"videos/test_{video_id}.mp4"
            Path("videos").mkdir(exist_ok=True)
            
            final_video = video_creator.create_video_with_pixel_art(
                audio_file,
                enhanced_script,
                output_file,
                analyzed_scenes=visual_scenes  # Use pre-analyzed scenes
            )
            
            video_queue.update_status(video_id, 'completed', 100)
            
            # Get file size
            file_size = os.path.getsize(output_file) / (1024 * 1024)
            
            await context.bot.send_message(
                user_id,
                "✅ <b>Тестовое видео готово!</b>\n\n"
                f"📖 {story['title']}\n"
                f"⏱️ Длительность: {duration:.1f} секунд\n"
                f"💾 Размер: {file_size:.1f} MB\n\n"
                "📥 Отправляю видео...",
                parse_mode='HTML'
            )
            
            # Send video file
            with open(output_file, 'rb') as video_file:
                await context.bot.send_video(
                    user_id,
                    video_file,
                    caption=f"🧪 <b>Тест: {story['title']}</b>\n\n"
                            f"Это 15-секундный тест.\n"
                            f"Проверьте:\n"
                            f"✓ Пиксельную анимацию\n"
                            f"✓ Качество озвучки\n"
                            f"✓ Субтитры\n"
                            f"✓ Синхронизацию\n\n"
                            f"Если все ОК - создавайте полное видео!",
                    supports_streaming=True,
                    parse_mode='HTML'
                )
            
            # Send analysis
            await context.bot.send_message(
                user_id,
                "📊 <b>Анализ теста:</b>\n\n"
                "Если видео выглядит хорошо:\n"
                "✅ Все настроено правильно\n"
                "✅ API ключи работают\n"
                "✅ Можно создавать полные видео\n\n"
                "Если есть проблемы:\n"
                "• Нет анимации → проверьте генерацию\n"
                "• Плохая озвучка → проверьте ElevenLabs API\n"
                "• Нет субтитров → проверьте timing\n\n"
                "Используйте /start для главного меню",
                parse_mode='HTML'
            )
            
        except Exception as e:
            video_queue.update_status(video_id, 'failed', 0)
            await context.bot.send_message(
                user_id,
                f"❌ <b>Ошибка при создании теста</b>\n\n"
                f"Ошибка: {str(e)}\n\n"
                "Проверьте:\n"
                "• API ключи в .env\n"
                "• Интернет соединение\n"
                "• Квоты API\n\n"
                "Попробуйте еще раз.",
                parse_mode='HTML'
            )
    
    async def show_queue(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show current video generation queue"""
        query = update.callback_query
        await query.answer()
        
        user_id = update.effective_user.id
        active = video_queue.get_active_video(user_id)
        
        if not active:
            keyboard = [[InlineKeyboardButton("« Назад", callback_data='back_to_menu')]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(
                "📭 <b>Очередь пуста</b>\n\n"
                "Нет активных видео в генерации.",
                reply_markup=reply_markup,
                parse_mode='HTML'
            )
            return
        
        progress = active.get('progress', 0)
        status = active.get('status', 'queued')
        story_title = active['story']['title']
        
        status_emoji = {
            'queued': '⏳',
            'generating': '🎬',
            'completed': '✅',
            'failed': '❌'
        }
        
        status_text = {
            'queued': 'В очереди',
            'generating': 'Генерация',
            'completed': 'Завершено',
            'failed': 'Ошибка'
        }
        
        progress_bar = '▓' * (progress // 10) + '░' * (10 - progress // 10)
        
        keyboard = [
            [InlineKeyboardButton("🔄 Обновить", callback_data='queue')],
        ]
        
        if status in ['queued', 'generating']:
            keyboard.append([
                InlineKeyboardButton("❌ Отменить", callback_data=f'cancel_video_{active["id"]}')
            ])
        
        keyboard.append([InlineKeyboardButton("« Назад", callback_data='back_to_menu')])
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            f"{status_emoji[status]} <b>{status_text[status]}</b>\n\n"
            f"📖 {story_title[:60]}...\n\n"
            f"📊 Прогресс: {progress}%\n"
            f"{progress_bar}\n\n"
            f"🕐 Создано: {active.get('created_at', 'N/A')[:16]}",
            reply_markup=reply_markup,
            parse_mode='HTML'
        )
    
    async def cancel_video(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Cancel video generation"""
        query = update.callback_query
        await query.answer()
        
        video_id = query.data.replace('cancel_video_', '')
        video_queue.remove(video_id)
        
        keyboard = [[InlineKeyboardButton("« В меню", callback_data='back_to_menu')]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "✅ <b>Генерация отменена</b>\n\n"
            "Видео удалено из очереди.",
            reply_markup=reply_markup,
            parse_mode='HTML'
        )
    
    async def show_history(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show video history"""
        query = update.callback_query
        await query.answer()
        
        user_id = update.effective_user.id
        videos = video_queue.get_user_videos(user_id)
        completed = [v for v in videos if v['status'] == 'completed']
        
        if not completed:
            keyboard = [[InlineKeyboardButton("« Назад", callback_data='back_to_menu')]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(
                "📚 <b>История пуста</b>\n\n"
                "Вы еще не создали ни одного видео.",
                reply_markup=reply_markup,
                parse_mode='HTML'
            )
            return
        
        keyboard = []
        for video in completed[-5:]:  # Last 5 videos
            title = video['story']['title'][:40]
            keyboard.append([
                InlineKeyboardButton(
                    f"📹 {title}...",
                    callback_data=f'download_{video["id"]}'
                )
            ])
        
        keyboard.append([InlineKeyboardButton("« Назад", callback_data='back_to_menu')])
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            f"📚 <b>История видео</b>\n\n"
            f"Всего создано: {len(completed)}\n"
            f"Последние 5 видео:",
            reply_markup=reply_markup,
            parse_mode='HTML'
        )
    
    async def download_video(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Download video from history"""
        query = update.callback_query
        await query.answer("Отправляю видео...")
        
        video_id = query.data.replace('download_', '')
        video_file = f"videos/{video_id}.mp4"
        
        if not os.path.exists(video_file):
            await query.edit_message_text(
                "❌ Видео не найдено или было удалено."
            )
            return
        
        with open(video_file, 'rb') as f:
            await context.bot.send_video(
                update.effective_user.id,
                f,
                caption="🎬 Ваше видео из истории"
            )
    
    async def show_settings(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show settings menu"""
        query = update.callback_query
        await query.answer()
        
        keyboard = [
            [InlineKeyboardButton("🎙️ Голос", callback_data='settings_voice')],
            [InlineKeyboardButton("📝 Субтитры", callback_data='settings_subs')],
            [InlineKeyboardButton("🎨 Качество", callback_data='settings_quality')],
            [InlineKeyboardButton("« Назад", callback_data='back_to_menu')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "⚙️ <b>Настройки</b>\n\n"
            "Здесь вы можете настроить параметры генерации видео.\n\n"
            "🎙️ <b>Голос:</b> Adam (спокойный мужской)\n"
            "📝 <b>Субтитры:</b> Белый текст, черная обводка\n"
            "🎨 <b>Качество:</b> 1080p Full HD\n",
            reply_markup=reply_markup,
            parse_mode='HTML'
        )
    
    async def quick_topics(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show popular topics for quick video creation"""
        query = update.callback_query
        await query.answer()
        
        topics = [
            ("🔍 Satoshi Nakamoto Mystery", "quick_satoshi"),
            ("🍕 Bitcoin Pizza Day", "quick_pizza"),
            ("💎 Lost Bitcoin Fortunes", "quick_lost"),
            ("⚡ Lightning Network", "quick_lightning"),
            ("🏛️ Bitcoin in El Salvador", "quick_salvador"),
            ("🏦 Mt Gox Collapse", "quick_mtgox"),
        ]
        
        keyboard = [[InlineKeyboardButton(name, callback_data=cb)] 
                   for name, cb in topics]
        keyboard.append([InlineKeyboardButton("« Назад", callback_data='back_to_menu')])
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "⚡ <b>Популярные темы</b>\n\n"
            "Быстрое создание видео на популярные темы.\n"
            "Выберите тему:",
            reply_markup=reply_markup,
            parse_mode='HTML'
        )
    
    async def quick_topic(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Quick create video from popular topic"""
        query = update.callback_query
        await query.answer()
        
        topic_map = {
            'quick_satoshi': 'Satoshi Nakamoto mystery and identity',
            'quick_pizza': 'Bitcoin Pizza Day 10000 BTC',
            'quick_lost': 'Lost Bitcoin fortunes forgotten wallets',
            'quick_lightning': 'Lightning Network Bitcoin scaling',
            'quick_salvador': 'Bitcoin legal tender El Salvador',
            'quick_mtgox': 'Mt Gox hack Bitcoin exchange collapse'
        }
        
        topic = topic_map.get(query.data, '')
        
        # Store in context and trigger topic receive
        context.user_data['topic'] = topic
        context.user_data['format'] = 'youtube'  # Default to YouTube
        
        # Create fake message for receive_topic
        class FakeMessage:
            text = topic
            async def reply_text(self, *args, **kwargs):
                return await query.message.reply_text(*args, **kwargs)
        
        fake_update = update
        fake_update.message = FakeMessage()
        
        await self.receive_topic(fake_update, context)
    
    async def cancel(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Cancel operation"""
        await update.message.reply_text(
            "❌ Операция отменена.\n\n"
            "Используйте /start для возврата в меню."
        )
        return ConversationHandler.END
    
    def run(self):
        """Start the bot"""
        print("🤖 Starting Bitcoin Story Bot...")
        print("✅ Bot is running!")
        self.app.run_polling()

def main():
    """Main entry point"""
    # Get bot token from environment or config
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not token:
        print("❌ Error: TELEGRAM_BOT_TOKEN not found!")
        print("Please set your Telegram bot token:")
        print("export TELEGRAM_BOT_TOKEN='your_token_here'")
        return
    
    # Create and run bot
    bot = BitcoinBot(token)
    bot.run()

if __name__ == '__main__':
    main()
