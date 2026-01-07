"""
Intelligent Script Analyzer
Analyzes story to determine tone, style, and key visual moments
"""

import json
import anthropic
import os

class StoryAnalyzer:
    """Analyzes story content to determine optimal presentation style"""
    
    def __init__(self):
        self.api_key = os.getenv('ANTHROPIC_API_KEY')
        if self.api_key:
            self.client = anthropic.Anthropic(api_key=self.api_key)
        else:
            self.client = None
    
    def analyze_story_tone(self, story: dict) -> dict:
        """Analyze story to determine optimal tone and style"""
        
        if not self.client:
            return self._get_default_tone()
        
        content = story.get('content', '')
        title = story.get('title', '')
        
        prompt = f"""Analyze this Bitcoin/crypto story and determine the optimal narrative tone and style.

Title: {title}

Story:
{content[:1000]}

Provide analysis in JSON format:
{{
  "primary_tone": "documentary|mystery|dramatic|technical|humorous",
  "emotional_weight": "light|medium|heavy",
  "pacing": "slow|medium|fast",
  "narrative_style": "educational|storytelling|investigative|analytical",
  "key_emotions": ["curiosity", "surprise", "tension", etc],
  "recommended_voice_settings": {{
    "stability": 0.4-0.7,
    "similarity_boost": 0.6-0.9,
    "style": "calm|intense|mysterious|authoritative"
  }},
  "story_type": "origin_story|mystery|tragedy|success|technical|scam|heist"
}}

Analyze the CONTENT and MOOD of the story to choose settings."""

        try:
            message = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            response = message.content[0].text.strip()
            
            # Clean JSON
            if response.startswith('```json'):
                response = response[7:]
            if response.startswith('```'):
                response = response[3:]
            if response.endswith('```'):
                response = response[:-3]
            response = response.strip()
            
            analysis = json.loads(response)
            return analysis
            
        except Exception as e:
            print(f"⚠️  Error analyzing tone: {e}")
            return self._get_default_tone()
    
    def _get_default_tone(self) -> dict:
        """Default tone settings"""
        return {
            "primary_tone": "documentary",
            "emotional_weight": "medium",
            "pacing": "medium",
            "narrative_style": "storytelling",
            "key_emotions": ["curiosity", "intrigue"],
            "recommended_voice_settings": {
                "stability": 0.55,
                "similarity_boost": 0.75,
                "style": "calm"
            },
            "story_type": "general"
        }
    
    def enhance_script_with_engagement(self, script: str, tone_analysis: dict) -> str:
        """Enhance script with viewer engagement and appropriate tone"""
        
        if not self.client:
            return script
        
        tone = tone_analysis.get('primary_tone', 'documentary')
        style = tone_analysis.get('narrative_style', 'storytelling')
        story_type = tone_analysis.get('story_type', 'general')
        
        prompt = f"""Enhance this Bitcoin story script to be more engaging while maintaining a {tone} tone.

CURRENT TONE: {tone}
NARRATIVE STYLE: {style}
STORY TYPE: {story_type}

GUIDELINES:
1. Add natural viewer engagement:
   - "But here's where it gets interesting..."
   - "You might wonder..."
   - "Now, this is the crucial part..."
   - "Here's what most people don't know..."

2. Maintain the {tone} tone throughout
3. Use pauses effectively: [PAUSE] for dramatic moments
4. Build tension naturally based on story type
5. Keep the documentary/narrative style - NOT salesy or clickbaity
6. Make it feel like a conversation, not a lecture

IMPORTANT: 
- Keep ALL the original facts and story details
- Don't exaggerate or sensationalize
- Maintain length (don't make it much longer/shorter)
- The tone should match the content (mystery = intriguing, technical = clear, tragedy = respectful)

Original script:
{script}

Return ONLY the enhanced script, no explanations."""

        try:
            message = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=8000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            enhanced = message.content[0].text.strip()
            return enhanced
            
        except Exception as e:
            print(f"⚠️  Error enhancing script: {e}")
            return script
    
    def extract_visual_scenes(self, script: str, tone_analysis: dict) -> list:
        """Extract specific visual moments from script for pixel art"""
        
        if not self.client:
            return self._get_default_scenes()
        
        # Determine number of scenes based on script length
        word_count = len(script.split())
        if word_count < 100:
            num_scenes = 2
        elif word_count < 500:
            num_scenes = 4
        elif word_count < 1500:
            num_scenes = 6-8
        else:
            num_scenes = 10-12
        
        story_type = tone_analysis.get('story_type', 'general')
        
        prompt = f"""Analyze this Bitcoin story script and extract {num_scenes} SPECIFIC visual moments for pixel art animation.

Story type: {story_type}

IMPORTANT RULES:
1. Extract ACTUAL moments from the text (not generic scenes)
2. If script says "person writes police report" → create scene "person at desk in police station writing"
3. If script says "Bitcoin stolen" → create scene with money/theft visual
4. Match the EXACT action/moment described in the text
5. Keep descriptions SIMPLE for 8-bit pixel art style

FORMAT for each scene:
- Quote the relevant text from script
- Describe what should be shown
- Timing in story (beginning/early/middle/late/end)

Script:
{script}

Return ONLY valid JSON:
{{
  "scenes": [
    {{
      "script_quote": "exact quote from script that this illustrates",
      "description": "what's happening in this moment",
      "pixel_art_elements": "simple description for pixel art: person at desk, bitcoin symbol, etc",
      "timing": "beginning|early|middle|late|end",
      "mood": "neutral|tense|mysterious|triumphant|tragic"
    }}
  ]
}}

Extract {num_scenes} scenes that match ACTUAL moments in the text."""

        try:
            message = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=4000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            response = message.content[0].text.strip()
            
            # Clean JSON
            if response.startswith('```json'):
                response = response[7:]
            if response.startswith('```'):
                response = response[3:]
            if response.endswith('```'):
                response = response[:-3]
            response = response.strip()
            
            scenes_data = json.loads(response)
            scenes = scenes_data.get('scenes', [])
            
            print(f"   Extracted {len(scenes)} scenes from script")
            for i, scene in enumerate(scenes[:3], 1):
                print(f"   Scene {i}: {scene.get('description', 'N/A')[:60]}...")
            
            return scenes
            
        except Exception as e:
            print(f"⚠️  Error extracting scenes: {e}")
            return self._get_default_scenes()
    
    def _get_default_scenes(self) -> list:
        """Default scenes fallback"""
        return [
            {
                "script_quote": "Default scene",
                "description": "Bitcoin symbol",
                "pixel_art_elements": "large bitcoin symbol centered",
                "timing": "beginning",
                "mood": "neutral"
            },
            {
                "script_quote": "Default scene",
                "description": "Person contemplating",
                "pixel_art_elements": "person standing, thinking",
                "timing": "end",
                "mood": "neutral"
            }
        ]
    
    def get_voice_settings_from_tone(self, tone_analysis: dict) -> dict:
        """Convert tone analysis to ElevenLabs voice settings"""
        
        recommended = tone_analysis.get('recommended_voice_settings', {})
        tone = tone_analysis.get('primary_tone', 'documentary')
        
        # Base settings for documentary style
        settings = {
            'stability': recommended.get('stability', 0.55),
            'similarity_boost': recommended.get('similarity_boost', 0.75),
            'style_exaggeration': 0.0,  # Keep natural
            'speaker_boost': True
        }
        
        # Adjust based on tone
        if tone == 'mystery':
            settings['stability'] = 0.45  # More variation for intrigue
            settings['similarity_boost'] = 0.80
        elif tone == 'dramatic':
            settings['stability'] = 0.40
            settings['similarity_boost'] = 0.85
        elif tone == 'technical':
            settings['stability'] = 0.65  # More stable for clarity
            settings['similarity_boost'] = 0.70
        elif tone == 'documentary':
            settings['stability'] = 0.55  # Balanced
            settings['similarity_boost'] = 0.75
        
        return settings

def analyze_and_prepare_story(story: dict, script: str) -> dict:
    """
    Main function: Analyze story and prepare everything for video creation
    Returns complete package with tone, enhanced script, scenes, and voice settings
    """
    
    analyzer = StoryAnalyzer()
    
    print("\n🔍 Analyzing story tone and style...")
    tone_analysis = analyzer.analyze_story_tone(story)
    
    print(f"   Primary tone: {tone_analysis.get('primary_tone')}")
    print(f"   Story type: {tone_analysis.get('story_type')}")
    print(f"   Narrative style: {tone_analysis.get('narrative_style')}")
    
    print("\n✍️  Enhancing script with engagement...")
    enhanced_script = analyzer.enhance_script_with_engagement(script, tone_analysis)
    
    print("\n🎨 Extracting visual scenes from story...")
    scenes = analyzer.extract_visual_scenes(enhanced_script, tone_analysis)
    
    print("\n🎙️  Determining voice settings...")
    voice_settings = analyzer.get_voice_settings_from_tone(tone_analysis)
    
    return {
        'tone_analysis': tone_analysis,
        'enhanced_script': enhanced_script,
        'visual_scenes': scenes,
        'voice_settings': voice_settings,
        'original_story': story
    }
