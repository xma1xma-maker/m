import telegram
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters
import os
import yt_dlp

# استبدل "YOUR_SECRET_TOKEN" بالتوكن السري والجديد الذي حصلت عليه
TOKEN = "8457914614:AAGwY3a0nc7jvkqeddl6ou63nnzDt-Mloko"

# دالة لمعالجة أمر /start
def start(update, context):
    update.message.reply_text('أهلاً بك! أرسل لي رابط فيديو من يوتيوب أو تيك توك أو انستغرام وسأقوم بتحميله لك.')

# دالة لمعالجة الروابط المرسلة
def download_video(update, context):
    url = update.message.text
    chat_id = update.message.chat_id
    
    # إرسال رسالة "جاري التحميل..."
    message = context.bot.send_message(chat_id=chat_id, text="جاري التحميل، يرجى الانتظار...")

    ydl_opts = {
        'outtmpl': f'{chat_id}_%(id)s.%(ext)s', # اسم فريد للملف
        'format': 'best[ext=mp4]/best', # أفضل جودة للفيديو بصيغة mp4
        'noplaylist': True,
        'quiet': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info_dict = ydl.extract_info(url, download=True)
            file_name = ydl.prepare_filename(info_dict)

        # إرسال الفيديو للمستخدم
        context.bot.send_video(chat_id=chat_id, video=open(file_name, 'rb'), supports_streaming=True)
        
        # حذف الرسالة "جاري التحميل..."
        context.bot.delete_message(chat_id=chat_id, message_id=message.message_id)
        
        # حذف الملف من السيرفر بعد إرساله لتوفير المساحة
        os.remove(file_name)

    except Exception as e:
        print(f"Error: {e}")
        # تعديل الرسالة لإعلام المستخدم بوجود خطأ
        context.bot.edit_message_text(text="عذراً، لم أتمكن من تحميل الفيديو. تأكد من أن الرابط صحيح.", chat_id=chat_id, message_id=message.message_id)


def main():
    # إعداد البوت
    updater = Updater(TOKEN, use_context=True)
    dp = updater.dispatcher

    # إضافة معالجات الأوامر والرسائل
    dp.add_handler(CommandHandler("start", start))
    # هذا الفلتر يستجيب فقط للرسائل التي تحتوي على روابط تبدأ بـ http
    dp.add_handler(MessageHandler(Filters.regex(r'https?://\S+' ), download_video))

    # بدء تشغيل البوت
    updater.start_polling()
    updater.idle()

if __name__ == '__main__':
    main()

