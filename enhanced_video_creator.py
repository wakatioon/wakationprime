"""
Enhanced Video Creator with Pixel Art Animation
Generates retro pixel-style scenes based on story content
"""

import os
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from moviepy.editor import *
import anthropic
import random

class PixelArtGenerator:
    """Generate pixel art scenes using AI and programmatic drawing"""
    
    def __init__(self):
        self.api_key = os.getenv('ANTHROPIC_API_KEY')
        if self.api_key:
            self.client = anthropic.Anthropic(api_key=self.api_key)
        else:
            self.client = None
        
        self.scenes_dir = Path("pixel_scenes")
        self.scenes_dir.mkdir(exist_ok=True)
    
    def extract_scenes_from_script(self, script: str) -> list:
        """Extract key scenes from script by analyzing [scene markers]"""
        
        # First try to extract [scene markers] from script
        import re
        scene_markers = re.findall(r'\[(.*?)\]', script)
        
        if scene_markers and len(scene_markers) >= 3:
            print(f"   Found {len(scene_markers)} scene markers in script")
            scenes = []
            for i, marker in enumerate(scene_markers[:12]):  # Max 12 scenes
                scenes.append({
                    'description': marker,
                    'pixel_prompt': marker.lower()
                })
            return scenes
        
        # Fallback: Use AI to extract scenes
        if not self.client:
            return self.get_default_scenes()
        
        # Count words for number of scenes
        word_count = len(script.split())
        if word_count < 100:
            num_scenes = 2
        elif word_count < 500:
            num_scenes = 4
        elif word_count < 1500:
            num_scenes = 6
        else:
            num_scenes = 8
        
        prompt = f"""Read this story and extract {num_scenes} KEY VISUAL MOMENTS that should be shown as pixel art scenes.

For each moment, describe:
1. What's happening (simple, clear description)
2. Who/what is in the scene

Story:
{script[:2000]}...

Return ONLY JSON:
{{
  "scenes": [
    {{
      "description": "Man sitting at computer typing",
      "pixel_prompt": "person at computer desk"
    }}
  ]
}}

Focus on CONCRETE visual moments, not abstract concepts.
Examples: "person at police station", "Bitcoin symbol", "money on desk", "person thinking"
Keep descriptions SIMPLE - old video game style."""

        try:
            message = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=2000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            response_text = message.content[0].text.strip()
            
            # Clean JSON
            if '```json' in response_text:
                response_text = response_text.split('```json')[1].split('```')[0]
            elif '```' in response_text:
                response_text = response_text.split('```')[1].split('```')[0]
            response_text = response_text.strip()
            
            scenes_data = json.loads(response_text)
            scenes = scenes_data.get('scenes', [])[:num_scenes]
            
            print(f"   Extracted {len(scenes)} scenes from story content")
            return scenes
            
        except Exception as e:
            print(f"   ⚠️  Error extracting scenes: {e}")
            return self.get_default_scenes()
    
    def get_default_scenes(self) -> list:
        """Default scenes for fallback"""
        return [
            {
                "description": "Bitcoin symbol",
                "pixel_prompt": "bitcoin symbol"
            },
            {
                "description": "Person thinking",
                "pixel_prompt": "person thinking"
            }
        ]
    
    def create_pixel_scene(self, scene_data: dict, scene_id: str) -> str:
        """Create pixel art scene based on analyzed scene data"""
        
        output_file = self.scenes_dir / f"scene_{scene_id}.png"
        
        # Get scene details
        description = scene_data.get('description', '').lower()
        elements = scene_data.get('pixel_art_elements', '').lower()
        mood = scene_data.get('mood', 'neutral')
        
        # Create pixel art
        width, height = 1920, 1080
        img = Image.new('RGB', (width, height), color='black')
        draw = ImageDraw.Draw(img)
        
        # Match scene based on description and elements
        keywords = description + ' ' + elements
        
        # Try to match specific scenarios first
        if any(word in keywords for word in ['police', 'station', 'report', 'writing', 'officer', 'complaint']):
            self._draw_police_station_scene(draw, width, height, mood)
        elif any(word in keywords for word in ['steal', 'theft', 'rob', 'hack', 'stolen', 'lost money']):
            self._draw_theft_scene(draw, width, height, mood)
        elif any(word in keywords for word in ['exchange', 'mt gox', 'platform', 'trading', 'crash']):
            self._draw_exchange_scene(draw, width, height, mood)
        elif any(word in keywords for word in ['pizza', 'buying', 'purchase', 'restaurant', 'food']):
            self._draw_pizza_scene(draw, width, height, mood)
        elif any(word in keywords for word in ['mining', 'computer farm', 'servers', 'racks']):
            self._draw_mining_scene(draw, width, height, mood)
        elif any(word in keywords for word in ['wallet', 'keys', 'password', 'forgotten', 'lost']):
            self._draw_wallet_scene(draw, width, height, mood)
        elif any(word in keywords for word in ['computer', 'desk', 'typing', 'working', 'laptop']):
            self._draw_computer_scene(draw, width, height)
        elif any(word in keywords for word in ['bitcoin', '₿', 'btc', 'crypto', 'coin']):
            self._draw_bitcoin_scene(draw, width, height)
        elif any(word in keywords for word in ['money', 'dollar', 'cash', 'bills', 'wealth']):
            self._draw_money_scene(draw, width, height)
        elif any(word in keywords for word in ['person', 'man', 'woman', 'people', 'character']):
            self._draw_person_scene(draw, width, height)
        elif any(word in keywords for word in ['thinking', 'wondering', 'confused', 'question']):
            self._draw_thinking_scene(draw, width, height, mood)
        elif any(word in keywords for word in ['city', 'skyline', 'building', 'office']):
            self._draw_city_scene(draw, width, height, mood)
        elif any(word in keywords for word in ['celebration', 'success', 'happy', 'rich']):
            self._draw_celebration_scene(draw, width, height, mood)
        elif any(word in keywords for word in ['sad', 'lost', 'crying', 'regret']):
            self._draw_sad_scene(draw, width, height, mood)
        else:
            # Default to generic scene
            self._draw_generic_scene(draw, width, height)
        
        img.save(output_file)
        print(f"      Created: {scene_data.get('description', 'scene')[:50]}")
        return str(output_file)
    
    def _draw_pixel_rect(self, draw, x, y, w, h, color, pixel_size=20):
        """Draw pixelated rectangle"""
        for px in range(0, w, pixel_size):
            for py in range(0, h, pixel_size):
                if px + pixel_size <= w and py + pixel_size <= h:
                    draw.rectangle(
                        [x + px, y + py, x + px + pixel_size - 2, y + py + pixel_size - 2],
                        fill=color
                    )
    
    def _draw_computer_scene(self, draw, width, height):
        """Person at computer"""
        pixel_size = 30
        
        # Desk
        self._draw_pixel_rect(draw, 400, 700, 1200, 300, '#654321', pixel_size)
        
        # Monitor
        self._draw_pixel_rect(draw, 700, 350, 600, 450, '#333333', pixel_size)
        self._draw_pixel_rect(draw, 730, 380, 540, 390, '#1a472a', pixel_size)
        
        # Person
        self._draw_pixel_rect(draw, 550, 500, 150, 150, '#FFE4C4', pixel_size)  # Head
        self._draw_pixel_rect(draw, 500, 650, 250, 300, '#4169E1', pixel_size)  # Body
    
    def _draw_bitcoin_scene(self, draw, width, height):
        """Bitcoin symbol"""
        pixel_size = 35
        cx, cy = width // 2, height // 2
        
        # Outer circle
        self._draw_pixel_rect(draw, cx - 300, cy - 300, 600, 600, '#FF9900', pixel_size)
        self._draw_pixel_rect(draw, cx - 250, cy - 250, 500, 500, '#000000', pixel_size)
        
        # B symbol
        self._draw_pixel_rect(draw, cx - 150, cy - 250, 60, 500, '#FF9900', pixel_size)
        self._draw_pixel_rect(draw, cx - 150, cy - 250, 250, 60, '#FF9900', pixel_size)
        self._draw_pixel_rect(draw, cx - 150, cy - 30, 250, 60, '#FF9900', pixel_size)
        self._draw_pixel_rect(draw, cx - 150, cy + 190, 250, 60, '#FF9900', pixel_size)
        self._draw_pixel_rect(draw, cx + 100, cy - 250, 60, 150, '#FF9900', pixel_size)
        self._draw_pixel_rect(draw, cx + 100, cy - 30, 60, 150, '#FF9900', pixel_size)
    
    def _draw_police_scene(self, draw, width, height):
        """Police station"""
        pixel_size = 30
        
        # Desk
        self._draw_pixel_rect(draw, 300, 650, 1400, 250, '#8B4513', pixel_size)
        
        # Officer
        self._draw_pixel_rect(draw, 800, 400, 150, 150, '#FFE4C4', pixel_size)
        self._draw_pixel_rect(draw, 750, 550, 250, 300, '#000080', pixel_size)
        self._draw_pixel_rect(draw, 780, 380, 190, 40, '#000080', pixel_size)  # Cap
        
        # Civilian
        self._draw_pixel_rect(draw, 450, 500, 150, 150, '#FFE4C4', pixel_size)
        self._draw_pixel_rect(draw, 400, 650, 250, 250, '#808080', pixel_size)
    
    def _draw_police_station_scene(self, draw, width, height, mood='neutral'):
        """Enhanced police station with writing person"""
        pixel_size = 28
        
        # Desk
        self._draw_pixel_rect(draw, 250, 650, 1500, 280, '#654321', pixel_size)
        
        # Person writing
        self._draw_pixel_rect(draw, 500, 480, 140, 140, '#FFE4C4', pixel_size)  # Head
        self._draw_pixel_rect(draw, 450, 620, 240, 280, '#4682B4', pixel_size)  # Body bent over
        
        # Paper on desk
        self._draw_pixel_rect(draw, 700, 700, 200, 150, '#FFFFFF', pixel_size)
        
        # Pen
        self._draw_pixel_rect(draw, 750, 720, 80, 20, '#000000', pixel_size)
        
        # Police officer standing
        self._draw_pixel_rect(draw, 1200, 400, 150, 150, '#FFE4C4', pixel_size)
        self._draw_pixel_rect(draw, 1150, 550, 250, 350, '#000080', pixel_size)
    
    def _draw_theft_scene(self, draw, width, height, mood='tense'):
        """Theft/robbery scene"""
        pixel_size = 35
        
        # Safe/vault
        self._draw_pixel_rect(draw, 600, 300, 700, 600, '#696969', pixel_size)
        self._draw_pixel_rect(draw, 680, 380, 540, 440, '#2F4F4F', pixel_size)
        
        # Safe door (open)
        self._draw_pixel_rect(draw, 550, 350, 100, 500, '#808080', pixel_size)
        
        # Money scattered
        bills = [(800, 500), (950, 550), (1100, 480), (900, 650)]
        for x, y in bills:
            self._draw_pixel_rect(draw, x, y, 120, 70, '#2E8B57', pixel_size)
        
        # Shadowy figure
        if mood == 'tense':
            self._draw_pixel_rect(draw, 1400, 400, 120, 120, '#1C1C1C', pixel_size)
            self._draw_pixel_rect(draw, 1350, 520, 220, 400, '#000000', pixel_size)
    
    def _draw_pizza_scene(self, draw, width, height, mood='neutral'):
        """Pizza purchase scene"""
        pixel_size = 32
        
        # Pizza boxes
        self._draw_pixel_rect(draw, 600, 500, 350, 300, '#D2691E', pixel_size)
        self._draw_pixel_rect(draw, 1000, 500, 350, 300, '#D2691E', pixel_size)
        
        # Bitcoin symbols on boxes
        self._draw_pixel_rect(draw, 700, 580, 150, 150, '#FF9900', pixel_size)
        self._draw_pixel_rect(draw, 1100, 580, 150, 150, '#FF9900', pixel_size)
        
        # Counter/table
        self._draw_pixel_rect(draw, 400, 800, 1200, 200, '#8B4513', pixel_size)
    
    def _draw_mining_scene(self, draw, width, height, mood='neutral'):
        """Bitcoin mining farm"""
        pixel_size = 30
        
        # Rows of servers/computers
        for row in range(3):
            for col in range(4):
                x = 300 + col * 400
                y = 250 + row * 280
                # Server rack
                self._draw_pixel_rect(draw, x, y, 300, 250, '#2C3E50', pixel_size)
                # Lights/indicators
                self._draw_pixel_rect(draw, x + 20, y + 20, 40, 40, '#00FF00', pixel_size)
                self._draw_pixel_rect(draw, x + 80, y + 20, 40, 40, '#00FF00', pixel_size)
    
    def _draw_wallet_scene(self, draw, width, height, mood='neutral'):
        """Digital wallet/keys"""
        pixel_size = 35
        
        # Wallet icon (center)
        cx, cy = width // 2, height // 2
        self._draw_pixel_rect(draw, cx - 300, cy - 250, 600, 500, '#8B4513', pixel_size)
        
        # Lock symbol
        self._draw_pixel_rect(draw, cx - 100, cy - 150, 200, 250, '#FFD700', pixel_size)
        self._draw_pixel_rect(draw, cx - 60, cy - 200, 120, 100, '#000000', pixel_size)
        
        # Key below
        self._draw_pixel_rect(draw, cx - 80, cy + 200, 160, 60, '#C0C0C0', pixel_size)
    
    def _draw_thinking_scene(self, draw, width, height, mood='neutral'):
        """Person thinking/confused"""
        pixel_size = 38
        
        cx, cy = width // 2, height // 2
        
        # Person
        self._draw_pixel_rect(draw, cx - 100, cy - 280, 200, 200, '#FFE4C4', pixel_size)
        self._draw_pixel_rect(draw, cx - 150, cy - 80, 300, 380, '#4682B4', pixel_size)
        
        # Thought bubble
        self._draw_pixel_rect(draw, cx + 200, cy - 400, 350, 280, '#FFFFFF', pixel_size)
        self._draw_pixel_rect(draw, cx + 240, cy - 360, 270, 200, '#000000', pixel_size)
        
        # Question mark in bubble
        self._draw_pixel_rect(draw, cx + 320, cy - 340, 110, 160, '#FFFFFF', pixel_size)
    
    def _draw_city_scene(self, draw, width, height, mood='neutral'):
        """City skyline"""
        pixel_size = 35
        
        # Buildings
        buildings = [
            (200, 400, 250, 600),
            (500, 300, 280, 700),
            (850, 450, 220, 550),
            (1150, 350, 260, 650),
            (1500, 500, 230, 500)
        ]
        
        colors = ['#34495E', '#2C3E50', '#7F8C8D', '#95A5A6', '#34495E']
        
        for i, (x, y, w, h) in enumerate(buildings):
            self._draw_pixel_rect(draw, x, y, w, h, colors[i], pixel_size)
            # Windows
            for row in range(3):
                for col in range(2):
                    wx = x + 40 + col * 80
                    wy = y + 40 + row * 150
                    self._draw_pixel_rect(draw, wx, wy, 60, 100, '#FFD700', pixel_size)
    
    def _draw_celebration_scene(self, draw, width, height, mood='triumphant'):
        """Success/celebration"""
        pixel_size = 38
        
        cx, cy = width // 2, height // 2
        
        # Person with arms up
        self._draw_pixel_rect(draw, cx - 100, cy - 300, 200, 200, '#FFE4C4', pixel_size)
        self._draw_pixel_rect(draw, cx - 150, cy - 100, 300, 350, '#4682B4', pixel_size)
        
        # Arms up
        self._draw_pixel_rect(draw, cx - 280, cy - 200, 120, 200, '#FFE4C4', pixel_size)
        self._draw_pixel_rect(draw, cx + 160, cy - 200, 120, 200, '#FFE4C4', pixel_size)
        
        # Money rain
        for i in range(12):
            x = 300 + i * 140
            y = 150 + (i % 3) * 80
            self._draw_pixel_rect(draw, x, y, 80, 50, '#2E8B57', pixel_size)
    
    def _draw_sad_scene(self, draw, width, height, mood='tragic'):
        """Sad/regretful scene"""
        pixel_size = 38
        
        cx, cy = width // 2, height // 2
        
        # Person sitting, head down
        self._draw_pixel_rect(draw, cx - 100, cy - 50, 200, 200, '#FFE4C4', pixel_size)  # Head
        self._draw_pixel_rect(draw, cx - 150, cy + 150, 300, 350, '#708090', pixel_size)  # Body
        
        # Arms on knees
        self._draw_pixel_rect(draw, cx - 220, cy + 200, 70, 200, '#FFE4C4', pixel_size)
        self._draw_pixel_rect(draw, cx + 150, cy + 200, 70, 200, '#FFE4C4', pixel_size)
        
        # Tear drops
        self._draw_pixel_rect(draw, cx - 40, cy + 100, 30, 60, '#4682B4', pixel_size)
        self._draw_pixel_rect(draw, cx + 10, cy + 120, 30, 60, '#4682B4', pixel_size)
    
    def _draw_money_scene(self, draw, width, height):
        """Money/cash"""
        pixel_size = 35
        
        bills = [
            (400, 300), (700, 400), (500, 600),
            (900, 500), (1100, 350)
        ]
        
        for x, y in bills:
            self._draw_pixel_rect(draw, x, y, 350, 200, '#2E8B57', pixel_size)
            self._draw_pixel_rect(draw, x + 140, y + 50, 70, 100, '#FFFFFF', pixel_size)
    
    def _draw_person_scene(self, draw, width, height):
        """Person standing"""
        pixel_size = 40
        
        cx, cy = width // 2, height // 2
        
        # Head
        self._draw_pixel_rect(draw, cx - 100, cy - 300, 200, 200, '#FFE4C4', pixel_size)
        # Body
        self._draw_pixel_rect(draw, cx - 150, cy - 100, 300, 400, '#4169E1', pixel_size)
        # Arms
        self._draw_pixel_rect(draw, cx - 250, cy - 50, 100, 250, '#FFE4C4', pixel_size)
        self._draw_pixel_rect(draw, cx + 150, cy - 50, 100, 250, '#FFE4C4', pixel_size)
        # Legs
        self._draw_pixel_rect(draw, cx - 120, cy + 300, 100, 250, '#2C3E50', pixel_size)
        self._draw_pixel_rect(draw, cx + 20, cy + 300, 100, 250, '#2C3E50', pixel_size)
    
    def _draw_exchange_scene(self, draw, width, height):
        """Trading/exchange"""
        pixel_size = 35
        
        # Screen with charts
        self._draw_pixel_rect(draw, 200, 200, 1500, 700, '#1a1a1a', pixel_size)
        
        # Green up arrow
        self._draw_pixel_rect(draw, 400, 400, 200, 300, '#00FF00', pixel_size)
        self._draw_pixel_rect(draw, 350, 500, 300, 100, '#00FF00', pixel_size)
        
        # Red down arrow
        self._draw_pixel_rect(draw, 1100, 500, 200, 300, '#FF0000', pixel_size)
        self._draw_pixel_rect(draw, 1050, 500, 300, 100, '#FF0000', pixel_size)
    
    def _draw_laptop_scene(self, draw, width, height):
        """Laptop"""
        pixel_size = 30
        
        # Laptop base
        self._draw_pixel_rect(draw, 400, 600, 1200, 400, '#2C3E50', pixel_size)
        
        # Screen
        self._draw_pixel_rect(draw, 500, 200, 1000, 450, '#34495E', pixel_size)
        self._draw_pixel_rect(draw, 540, 240, 920, 370, '#27AE60', pixel_size)
    
    def _draw_generic_scene(self, draw, width, height):
        """Generic geometric pattern"""
        pixel_size = 40
        
        colors = ['#E74C3C', '#3498DB', '#2ECC71', '#F39C12', '#9B59B6']
        
        for i in range(4):
            for j in range(2):
                x = 350 + i * 350
                y = 300 + j * 400
                color = random.choice(colors)
                self._draw_pixel_rect(draw, x, y, 250, 250, color, pixel_size)

class EnhancedVideoCreator:
    """Enhanced video creator with pixel art"""
    
    def __init__(self):
        self.pixel_gen = PixelArtGenerator()
    
    def create_animated_scene(self, scene_file: str, duration: float) -> VideoClip:
        """Create animated scene with zoom effect"""
        
        img = ImageClip(scene_file).set_duration(duration)
        
        # Subtle zoom in/out
        def zoom_effect(t):
            progress = t / duration
            zoom = 1.0 + 0.03 * np.sin(2 * np.pi * progress)
            return zoom
        
        img = img.resize(lambda t: zoom_effect(t))
        img = img.crossfadein(0.3).crossfadeout(0.3)
        
        return img
    
    def create_video_with_pixel_art(
        self,
        audio_file: str,
        script: str,
        output_file: str,
        analyzed_scenes: list = None
    ) -> str:
        """Create video with pixel art scenes"""
        
        print("\n🎨 Generating pixel art scenes...")
        
        # Use analyzed scenes if provided, otherwise extract from script
        if analyzed_scenes:
            scenes = analyzed_scenes
            print(f"   Using {len(scenes)} pre-analyzed scenes")
        else:
            scenes = self.pixel_gen.extract_scenes_from_script(script)
            print(f"   Found {len(scenes)} scenes")
        
        # Generate pixel art for each scene
        scene_files = []
        for i, scene in enumerate(scenes):
            scene_desc = scene.get('description', '')[:50]
            print(f"   Creating scene {i+1}/{len(scenes)}: {scene_desc}...")
            
            scene_file = self.pixel_gen.create_pixel_scene(
                scene,  # Pass full scene dict with mood, elements, etc
                f"{i:03d}"
            )
            scene_files.append(scene_file)
        
        print("\n🎬 Creating video...")
        
        # Load audio
        audio = AudioFileClip(audio_file)
        total_duration = audio.duration
        
        # Duration per scene
        scene_duration = total_duration / len(scene_files)
        
        # Create animated clips
        video_clips = []
        for scene_file in scene_files:
            clip = self.create_animated_scene(scene_file, scene_duration)
            video_clips.append(clip)
        
        # Concatenate
        final_video = concatenate_videoclips(video_clips, method="compose")
        final_video = final_video.set_audio(audio)
        
        # Add subtitles
        srt_file = audio_file.replace('.mp3', '.srt')
        if os.path.exists(srt_file):
            print("   Adding subtitles...")
            final_video = self.add_subtitles(final_video, srt_file)
        
        # Render
        print(f"\n⏳ Rendering...")
        final_video.write_videofile(
            output_file,
            fps=30,
            codec='libx264',
            audio_codec='aac',
            threads=4,
            preset='medium',
            logger=None  # Suppress verbose output
        )
        
        # Cleanup
        audio.close()
        final_video.close()
        for clip in video_clips:
            clip.close()
        
        print(f"\n✅ Video created: {output_file}")
        return output_file
    
    def add_subtitles(self, video: VideoClip, srt_file: str) -> VideoClip:
        """Add subtitles to video"""
        
        try:
            # Parse SRT file
            subtitles = self._parse_srt(srt_file)
            
            # Create subtitle clips
            subtitle_clips = []
            
            for sub in subtitles:
                txt_clip = TextClip(
                    sub['text'],
                    fontsize=70,
                    font='Arial-Bold',
                    color='white',
                    stroke_color='black',
                    stroke_width=3,
                    size=(video.w - 200, None),
                    method='caption',
                    align='center'
                )
                
                txt_clip = txt_clip.set_position(('center', video.h - 200))
                txt_clip = txt_clip.set_start(sub['start'])
                txt_clip = txt_clip.set_duration(sub['end'] - sub['start'])
                
                subtitle_clips.append(txt_clip)
            
            # Composite
            if subtitle_clips:
                video = CompositeVideoClip([video] + subtitle_clips)
            
            return video
            
        except Exception as e:
            print(f"   ⚠️  Error adding subtitles: {e}")
            return video
    
    def _parse_srt(self, srt_file: str) -> list:
        """Parse SRT subtitle file"""
        
        with open(srt_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        subtitles = []
        blocks = content.strip().split('\n\n')
        
        for block in blocks:
            lines = block.split('\n')
            if len(lines) >= 3:
                time_line = lines[1]
                start, end = time_line.split(' --> ')
                
                start_sec = self._time_to_seconds(start)
                end_sec = self._time_to_seconds(end)
                
                text = ' '.join(lines[2:])
                
                subtitles.append({
                    'start': start_sec,
                    'end': end_sec,
                    'text': text
                })
        
        return subtitles
    
    def _time_to_seconds(self, time_str: str) -> float:
        """Convert SRT time to seconds"""
        time_part, millis = time_str.split(',')
        h, m, s = map(int, time_part.split(':'))
        total = h * 3600 + m * 60 + s + int(millis) / 1000
        return total
