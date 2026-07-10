# Telegram AI Agent (Hermes Clone)

Bu ko'p funksiyali Telegram bot agenti bo'lib, har qanday LLM provayderlari (OpenAI, Anthropic, Google Gemini, Groq, kabi) orqali savollarga javob beradi va kunlik AI yangiliklarini (modellar, tekin limitlar haqida) taqdim eta oladi.

## Xususiyatlari
- **Multi-provider qo'llab-quvvatlash**: `litellm` yordamida OpenAI, Anthropic, Gemini va boshqa ko'plab provayderlarni ishlatish.
- **Foydalanuvchi sozlamalari**: Har bir foydalanuvchi o'z provayderi, modeli va API kalitini o'rnatishi mumkin.
- **Kunlik Yangiliklar (Vaqtli topshiriqlar)**: Bot avtomatik ravishda Internetdan so'nggi AI modellari va API limitlari haqida qidiradi (DuckDuckGo orqali) va obuna bo'lgan foydalanuvchilarga jo'natadi.

## O'rnatish

1. Repozitoriyni klonlang:
   ```bash
   git clone <repo_url>
   cd telegram_agent
   ```

2. Virtual muhit (Virtual Environment) yarating va faollashtiring:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Kerakli paketlarni o'rnating:
   ```bash
   pip install -r requirements.txt
   ```

4. Telegram Bot Tokenini eksport qiling (BotFather'dan olingan):
   ```bash
   export TELEGRAM_BOT_TOKEN="sizning_bot_tokeningiz"
   ```

5. Botni ishga tushiring:
   ```bash
   python bot.py
   ```

## Serverga yuklash (Deploy qilish) - Render.com orqali

Ushbu repozitoriyada `render.yaml` fayli mavjud, shu sababli uni [Render](https://render.com) ga juda oson yuklashingiz mumkin:

1. Ushbu loyihani o'zingizning GitHub akkauntingizga yuklang.
2. Render.com saytiga kirib, **"Blueprints"** -> **"New Blueprint Instance"** tugmasini bosing.
3. Loyihangizning GitHub repozitoriyasini tanlang.
4. Render sizdan `TELEGRAM_BOT_TOKEN` qiymatini kiritishingizni so'raydi (BotFather dan olingan tokenni kiriting).
5. "Apply" yoki "Create" tugmasini bosing.
6. Render botingizni avtomatik ishga tushiradi va u to'xtovsiz (24/7) ishlaydi!

## Foydalanish (Bot Ichida)

- `/start` - Botni boshlash va asosiy ma'lumotlarni ko'rish.
- `/set_provider <provayder_nomi>` - Provayderni tanlash (masalan: `openai`, `anthropic`, `gemini`).
- `/set_model <model_nomi>` - Modelni tanlash (masalan: `gpt-3.5-turbo`, `claude-3-opus-20240229`).
- `/set_apikey <api_kalit>` - O'zingizning API kalitingizni kiriting.
- `/daily_news` - Kunlik yangiliklar xabarnomasini yoqish yoki o'chirish.

Shunchaki istalgan savolni yozing va bot siz tanlagan provayder va model orqali sizga javob qaytaradi!
