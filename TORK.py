from telegram import Update, ChatPermissions
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters
from googlesearch import search
import logging
import random
import asyncio
from datetime import datetime

# تنظیمات ربات
BOT_TOKEN = "8409359651:AAGWv3X02KR6quv6uQX-gK6ZXEppLnAB8WU"

# تنظیمات logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# تنظیمات مدیریت گروه
BAD_WORDS = ["فحش", "ناسزا", "اسپم", "تبلیغ", "لینک مخرب"]
ALLOWED_DOMAINS = ["t.me", "telegram.org", "github.com"]

# پایگاه داده دانش
KNOWLEDGE_BASE = {
    "سلام": ["درود! 🤖 چطور می‌تونم کمکتون کنم؟", "سلام عزیزم! 😊 چه سوالی داری؟"],
    "چطوری": ["من همیشه خوبم! ممنون که پرسیدی 😊", "عالیام! آماده پاسخگویی به سوالاتتم 🚀"],
    "خداحافظ": ["خدانگهدار! 🙋‍♂️ همیشه در خدمتم", "بای عزیزم! 💖 منتظر سوالات بعدیت هستم"],
    "ممنون": ["خواهش می‌کنم! 😊 همیشه خوشحال می‌شم کمک کنم", "قابلی نداشت! 🎯 هر وقت نیاز داشتی در خدمتم"],
}

async def simulate_thinking():
    """شبیه‌سازی فرآیند فکر کردن"""
    thinking_stages = [
        "🔍 در حال جستجو در پایگاه داده...",
        "🤔 در حال پردازش اطلاعات...",
        "🧠 تحلیل نتایج...",
        "🎯 آماده‌سازی پاسخ..."
    ]
    
    for stage in thinking_stages:
        await asyncio.sleep(0.8)
        yield stage

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دستور /start"""
    user = update.effective_user
    await update.message.reply_text(
        f"👋 سلام {user.first_name}! به هوش مصنوعی پیشرفته خوش آمدید! 🤖\n\n"
        "✨ من می‌تونم:\n"
        "• به سوالاتت پاسخ بدم 🔍\n"
        "• اطلاعات رو برات جستجو کنم 🌐\n"
        "• گروه رو مدیریت کنم 👮♂️\n\n"
        "🚀 فقط کافیه سوالت رو بپرسی!"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """پردازش پیام‌های کاربر"""
    # اول مدیریت گروه رو چک کن
    if await auto_moderate(update, context):
        return
    
    # سپس پردازش پیام کاربر
    user_message = update.message.text.lower()
    
    # پاسخ به سوالات عمومی
    for keyword, answers in KNOWLEDGE_BASE.items():
        if keyword in user_message:
            response = random.choice(answers)
            await update.message.reply_text(response)
            return
    
    # برای سوالات دیگر، جستجوی پیشرفته
    await advanced_search(update, context, user_message)  # اضافه کردن context به عنوان پارامتر

async def auto_moderate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """مدیریت خودکار گروه"""
    if update.message.chat.type not in ["group", "supergroup"]:
        return False
    
    text = update.message.text or ""
    text_lower = text.lower()
    
    # بررسی فحش و کلمات ممنوعه
    contains_bad_word = any(bad_word in text_lower for bad_word in BAD_WORDS)
    
    # بررسی لینک‌های غیرمجاز
    contains_link = any(link in text_lower for link in ["http://", "https://", "t.me/"])
    contains_allowed_link = any(domain in text_lower for domain in ALLOWED_DOMAINS)
    
    if contains_bad_word or (contains_link and not contains_allowed_link):
        try:
            # حذف پیام
            await context.bot.delete_message(
                chat_id=update.effective_chat.id,
                message_id=update.message.message_id
            )
            
            # اخطار به کاربر
            warning_msg = await update.message.reply_text(
                f"⚠️ کاربر {update.effective_user.first_name}!\n"
                f"ارسال محتوای نامناسب مجاز نیست.\n"
                f"در صورت تکرار، اخراج خواهید شد!"
            )
            
            # حذف پیام اخطار پس از 10 ثانیه
            await asyncio.sleep(10)
            await context.bot.delete_message(
                chat_id=update.effective_chat.id,
                message_id=warning_msg.message_id
            )
            
            return True
        except Exception as e:
            logger.error(f"خطا در مدیریت گروه: {e}")
    
    return False

async def advanced_search(update: Update, context: ContextTypes.DEFAULT_TYPE, query: str):  # اضافه کردن context به عنوان پارامتر
    """جستجوی پیشرفته با شبیه‌سازی هوش مصنوعی"""
    try:
        # نمایش پیام "در حال پردازش"
        processing_msg = await update.message.reply_text("⏳ در حال پردازش سوال شما...")
        
        # شبیه‌سازی فرآیند فکر کردن
        thinking_messages = []
        async for stage in simulate_thinking():
            thinking_msg = await update.message.reply_text(stage)
            thinking_messages.append(thinking_msg.message_id)
        
        # انجام جستجوی واقعی
        await processing_msg.edit_text("🌐 در حال اتصال به سرورهای دانش...")
        
        results = list(search(query, num_results=5, advanced=True, lang="fa"))
        
        if results:
            # حذف پیام‌های thinking
            for msg_id in thinking_messages:
                try:
                    await context.bot.delete_message(chat_id=update.effective_chat.id, message_id=msg_id)
                except:
                    pass
            
            # ساخت پاسخ حرفه‌ای
            response = f"🎯 **نتایج جستجو برای:** {query}\n\n"
            response += f"📊 *تعداد نتایج یافت شده:* {len(results)}\n"
            response += f"⏰ *زمان پاسخگویی:* {datetime.now().strftime('%H:%M:%S')}\n\n"
            response += "🔍 **برترین نتایج:**\n\n"
            
            for i, result in enumerate(results[:3], 1):
                title = getattr(result, 'title', 'بدون عنوان')
                url = getattr(result, 'url', '#')
                desc = getattr(result, 'description', 'بدون توضیح')
                
                response += f"{i}. **{title}**\n"
                response += f"   📝 {desc[:120]}...\n"
                response += f"   🔗 [مشاهده منبع]({url})\n\n"
            
            response += "💡 *نکته:* برای اطلاعات بیشتر روی لینک‌ها کلیک کن!"
            
            await update.message.reply_text(response, parse_mode="Markdown")
            
        else:
            await update.message.reply_text(
                "🤷‍♂️ نتونستم اطلاعات مرتبطی پیدا کنم!\n\n"
                "✨ می‌تونی:\n"
                "• سوالت رو دقیق‌تر بپرسی\n"
                "• از کلمات کلیدی مختلف استفاده کنی\n"
                "• یا یه سوال دیگه بپرسی!"
            )
            
    except Exception as e:
        logger.error(f"خطا در جستجو: {e}")
        await update.message.reply_text(
            "⚠️ متأسفم! یه مشکل فنی پیش اومده.\n\n"
            "🔧 تیم پشتیبانی ما در حال بررسی مشکل هست.\n"
            "لطفاً چند دقیقه دیگه دوباره تلاش کن!"
        )

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """مدیریت خطاها"""
    logger.error(f"خطا: {context.error}")
    
    if update and update.effective_message:
        await update.effective_message.reply_text(
            "⚡ متأسفم! یه مشکل غیرمنتظره پیش اومده.\n"
            "🛠️ لطفاً کمی صبر کن و دوباره تلاش کن!"
        )

def main():
    """اجرای اصلی ربات"""
    application = Application.builder().token(BOT_TOKEN).build()
    
    # اضافه کردن handlerها
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # مدیریت خطاها
    application.add_error_handler(error_handler)
    
    # اطلاعات شروع
    print("🤖 ربات هوش مصنوعی پیشرفته راه‌اندازی شد!")
    print("🚀 در حال اتصال به سرورهای تلگرام...")
    print("✅ آماده پاسخگویی به سوالات کاربران!")
    print("👮♂️ حالت مدیریت گروه فعال شد!")
    
    application.run_polling()

if __name__ == '__main__':
    main()