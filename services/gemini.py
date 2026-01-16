from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

# OpenRouter Configuration
API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = "https://openrouter.ai/api/v1"

def generate_post(topic):
    """
    Generates a telegram post content based on the given topic using OpenRouter.
    """
    if not API_KEY:
        return "Error: OPENROUTER_API_KEY not found in .env"

    try:
        client = OpenAI(
            base_url=BASE_URL,
            api_key=API_KEY,
        )

        prompt = f"""
        You are a professional social media manager for a Telegram channel.
        Create a short, engaging, and valuable Telegram post about the following topic: "{topic}".
        
        Requirements:
        1. Language: Persian (Farsi).
        2. Tone: Friendly, informative, and engaging.
        3. Structure: 
           - Catchy Headline (with emojis)
           - Main content (2-3 short paragraphs)
           - Bullet points if necessary
           - Call to Action (e.g., "Join us for more")
           - Relevant Hashtags
        4. Length: Under 1000 characters.
        """
        
        completion = client.chat.completions.create(
            # Using free Gemini model available on OpenRouter
            # Options: "google/gemini-pro" or "google/gemini-2.0-flash-exp:free"
            model="google/gemini-2.0-flash-exp:free", 
            messages=[
                {"role": "user", "content": prompt}
            ],
            extra_headers={
                "HTTP-Referer": "https://github.com/TelegramBot", # Optional, for OpenRouter rankings
                "X-Title": "Telegram Channel Bot"
            }
        )
        
        return completion.choices[0].message.content
    except Exception as e:
        return f"Error generating content: {e}"
