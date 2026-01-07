"""
Enhanced Script Generator - Documentary-style with audience engagement
"""

import json
import anthropic
import os
from datetime import datetime
import sys
sys.path.append('..')
import bitcoin_channel.config as config

class ScriptGenerator:
    def __init__(self):
        """Initialize Claude API"""
        try:
            api_key = os.getenv('ANTHROPIC_API_KEY') or config.ANTHROPIC_API_KEY
            self.client = anthropic.Anthropic(api_key=api_key)
            print("✅ Connected to Claude API")
        except Exception as e:
            print(f"❌ Failed to connect to Claude: {e}")
            self.client = None
    
    def calculate_reading_time(self, text):
        """Calculate approximate reading time"""
        word_count = len(text.split())
        minutes = word_count / config.WORDS_PER_MINUTE
        return word_count, minutes
    
    def generate_script(self, story):
        """Generate documentary-style script with audience engagement"""
        if not self.client:
            print("⚠️  Claude API not available")
            return story['content']
        
        print(f"\n📝 Generating documentary-style script...")
        
        try:
            word_count, current_minutes = self.calculate_reading_time(story['content'])
            
            # Adjust target based on format
            target_min = config.TARGET_WORDS_MIN
            target_max = config.TARGET_WORDS_MAX
            
            prompt = f"""You are a professional documentary scriptwriter. Create an engaging narrative script for a YouTube video.

STORY:
Title: {story['title']}
Content: {story['content']}

TARGET: {target_min}-{target_max} words ({target_min//150}-{target_max//150} minutes)

CRITICAL STYLE - DOCUMENTARY NARRATION:

1. TONE: Calm, measured, documentary-style
   - Like a BBC or Netflix documentary narrator
   - Thoughtful pacing, not rushed
   - Build intrigue through storytelling, not hype
   - Let facts create drama

2. AUDIENCE ENGAGEMENT (IMPORTANT!):
   Add these naturally throughout:
   
   • Rhetorical questions:
     "But you might ask yourself..."
     "What would you do in this situation?"
   
   • Direct address:
     "Now, here's where it gets interesting..."
     "Let me explain what happened next..."
   
   • Anticipate thoughts:
     "You're probably wondering..."
     "At this point, you might be thinking..."
   
   • Build suspense:
     "But wait, there's more..."
     "And here's what nobody expected..."
   
   • Contextual pauses:
     "Think about that for a moment..."
     "Let that sink in..."

3. SCENE MARKERS (for pixel art):
   Include brief scene descriptions in [brackets]:
   [A man sitting at computer, late at night]
   [Bitcoin logo glowing on dark screen]
   [Police station, person filing report]
   [Money scattered on desk]
   
   Add 8-12 scene markers at key story moments.

4. STRUCTURE:
   • Hook (30 sec): Most dramatic moment or question
   • Context (2-3 min): Background, setup
   • Story (10-12 min): Events unfold with engagement
   • Revelation: Key facts at strategic points
   • Impact (2-3 min): Consequences
   • Conclusion (1 min): Final reflection

5. PACING:
   - Short, clear sentences
   - Natural speech rhythm
   - Pauses with ... for effect
   - Vary sentence length for interest

EXAMPLE OPENING:

"Let me tell you about the most expensive meal in history.

[A man sitting at computer, ordering food online]

May 22nd, 2010. A programmer named Laszlo Hanyecz was hungry. He went online and ordered two pizzas. Nothing unusual about that, right?

But here's what makes this different...

[Bitcoin logo appears on screen]

He paid with Bitcoin. 10,000 Bitcoin, to be exact.

Now, you're probably thinking, so what? Well, let me put that in perspective...

[Calculator showing increasing numbers]

At today's prices, those pizzas cost over 600 million dollars.

But wait. Before you think this was a mistake, let me explain what really happened here..."

Write the COMPLETE script. Include [scene markers]. Keep documentary tone throughout.
Output ONLY the script, nothing else."""

            message = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=16000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            script = message.content[0].text.strip()
            word_count, minutes = self.calculate_reading_time(script)
            
            print(f"   ✅ Generated: {word_count} words (~{minutes:.1f} min)")
            
            return script
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
            return story['content']
