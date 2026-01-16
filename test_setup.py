import os
import sys

def check_setup():
    print("🔍 Checking setup...\n")
    
    # 1. Check Python Version
    print(f"✅ Python Version: {sys.version.split()[0]}")

    # 2. Check Dependencies
    packages = ["telegram", "openai", "apscheduler", "dotenv"]
    missing = []
    for package in packages:
        try:
            __import__(package)
            print(f"✅ Library found: {package}")
        except ImportError:
            print(f"❌ Library missing: {package}")
            missing.append(package)
    
    if missing:
        print("\n⚠️  Some dependencies are missing. Please run:")
        print("   pip install -r requirements.txt")
        return

    # 3. Check .env and Keys
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        token = os.getenv("TELEGRAM_BOT_TOKEN")
        ar_key = os.getenv("OPENROUTER_API_KEY")
        
        if token and "your_telegram_bot_token" not in token:
            print(f"✅ Telegram Token found: {token[:5]}...*****")
        else:
            print("❌ Telegram Token missing or default in .env")

        if ar_key and "your_openrouter_api_key" not in ar_key:
            print(f"✅ OpenRouter API Key found: {ar_key[:5]}...*****")
        else:
            print("❌ OpenRouter API Key missing or default in .env")
            
    except Exception as e:
        print(f"❌ Error checking .env: {e}")

    print("\n-------------------------------------------")
    print("👉 If everything is green, run: python main.py")
    print("-------------------------------------------")

if __name__ == "__main__":
    check_setup()
