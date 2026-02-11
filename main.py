from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, InputMediaPhoto, InputMediaVideo
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, CallbackQueryHandler, MessageHandler, filters
from telegram.constants import ParseMode
from telegram.error import BadRequest
from ig import fetch_instagram_data

TOKEN = "8293876006:AAHeEyeMsz6jUPkeSl7cPGo5qNEiPUVXEBw"

async def instagram_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if not update.message or not update.message.text:
        return

    text = update.message.text.strip()

    if "instagram.com" not in text:
        return

    processing = await update.message.reply_text("⏳ Processing your link...")

    data = fetch_instagram_data(text)

    if "error" in data:
        await processing.edit_text(f"❌ Error: {data['error']}")
        return

    photos = data.get("photos_hd", [])
    videos = data.get("videos_hd", [])
    profile_pic = data["profile"].get("avatar_hd")

    # Detect media type
    if photos and videos:
        media_type = "Carousel"
    elif videos:
        media_type = "Video"
    elif len(photos) > 1:
        media_type = "Carousel"
    else:
        media_type = "Photo"

    caption_text = f"""
<b>{data['profile']['full_name']}</b> {'✔️' if data['profile']['is_verified'] else ''}

👤 <b>Username:</b> @{data['profile']['username']}
📂 <b>Media Type:</b> {media_type}
❤️ <b>Likes:</b> {data['likes']}
💬 <b>Comments:</b> {data['comment_count']}

<blockquote>{data['caption'] or 'No caption available.'}</blockquote>
"""

    # ✅ 1. Send profile picture first
    try:
        if profile_pic:
            await update.message.reply_photo(
                photo=profile_pic,
                caption=caption_text,
                parse_mode="HTML"
            )
    except:
        pass

    # ✅ 2. Try sending album
    media_group = []

    for p in photos:
        media_group.append(InputMediaPhoto(media=p))

    for v in videos:
        media_group.append(InputMediaVideo(media=v))

    try:
        if media_group:
            await update.message.reply_media_group(media_group)
            await processing.delete()
            return
    except:
        pass  # If album fails, fallback below

    # ✅ 3. Fallback: send one by one
    for p in photos:
        try:
            await update.message.reply_photo(photo=p)
        except:
            continue

    for v in videos:
        try:
            await update.message.reply_video(video=v)
        except:
            try:
                await update.message.reply_document(v)
            except:
                continue

    await processing.delete()
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user = update.effective_user
    mention = user.mention_html()

    welcome = f"""
💠 <b>Hello {mention}</b> 👋

<blockquote><b>📱 Send me any Instagram link</b> in <i>public format</i> to get detailed media from it.
</blockquote>
Ex: <code>https://www.instagram.com/reel/XXXXXXXX/</code>
"""

    keyboard = [
        [
            InlineKeyboardButton("🔗 Updates", url="https://t.me/zerobombing"),
            InlineKeyboardButton("ℹ️ More", callback_data="more")
        ]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=welcome,
        parse_mode=ParseMode.HTML,
        reply_markup=reply_markup,
        reply_to_message_id=update.message.message_id,
        disable_web_page_preview=True
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = """
📌 <b>Help & Support Center</b>

<blockquote>
Welcome to the official help section of InstaReelDLBot.
This guide explains how to use the bot efficiently and get the best results.
</blockquote>

🚀 <b>How To Use</b>  
Simply copy a public Instagram post link and send it here.  
The bot will automatically detect and process the media.

📂 <b>Supported Content</b>  
Reels • Videos • Photos • Carousel Posts  

🎬 <b>Quality Assurance</b>  
All downloads are delivered in the highest resolution available.

⚡ <b>Fast Processing</b>  
Optimized servers ensure quick response times without delay.

🛡 <b>Privacy Focused</b>  
We do not store links, downloads, or personal data.

⚠️ <b>Important Notice</b>  
Private accounts and restricted content cannot be accessed.

<blockquote>
For the best experience, always make sure the Instagram link is public and valid.
</blockquote>
"""

    keyboard = [
        [
            InlineKeyboardButton("☕ Buy Coffee", url="https://t.me/what_t_fuck_9"),
            InlineKeyboardButton("📩 Contact", url="https://t.me/what_t_fuck_9")
        ]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=text,
        parse_mode=ParseMode.HTML,
        reply_to_message_id=update.message.message_id,
        reply_markup=reply_markup,
        disable_web_page_preview=True
    )
async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = """
📌 <b>About InstaReelDLBot</b>

<blockquote>
A <b>premium</b> Instagram media downloader built for speed, quality, and simplicity.
</blockquote>

🚀 <b>High-Speed Engine</b>  
Optimized for instant media processing without delays.

🎬 <b>Full HD & Original Quality</b>  
Downloads media in the highest resolution available.

📂 <b>Complete Media Support</b>  
Reels • Videos • Photos • Carousel Posts

🛡 <b>Privacy Focused</b>  
No user data stored. No activity tracking.

⚡ <b>Simple Workflow</b>  
Just paste a public Instagram link and receive your media within seconds.

<blockquote><b>Send a public link</b> anytime to start downloading.</blockquote>
"""

    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=text,
        parse_mode=ParseMode.HTML,
        reply_to_message_id=update.message.message_id
    )


async def more_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    text = """
📌 <b>About InstaReelDLBot</b>

<blockquote>
A <b>premium</b> Instagram media downloader built for speed, quality, and simplicity.
</blockquote>

🚀 <b>High-Speed Engine</b>  
Optimized for instant media processing without delays.

🎬 <b>Full HD & Original Quality</b>  
Downloads media in the highest resolution available.

📂 <b>Complete Media Support</b>  
Reels • Videos • Photos • Carousel Posts

🛡 <b>Privacy Focused</b>  
No user data stored. No activity tracking.

⚡ <b>Simple Workflow</b>  
Just paste a public Instagram link and receive your media within seconds.

<blockquote><b>Send a public link</b> anytime to start downloading.</blockquote>
"""

    keyboard = [
        [InlineKeyboardButton("🔙 Back", callback_data="back")]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    try:
        await query.edit_message_text(
            text=text,
            parse_mode=ParseMode.HTML,
            reply_markup=reply_markup,
            disable_web_page_preview=True
        )
    except BadRequest:
        pass


async def back_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user = update.effective_user
    mention = user.mention_html()

    welcome = f"""
💠 <b>Hello {mention}</b> 👋

<blockquote><b>📱 Send me any Instagram link</b> in <i>public format</i> to get detailed media from it.
</blockquote>
Ex: <code>https://www.instagram.com/reel/XXXXXXXX/</code>
"""

    keyboard = [
        [
            InlineKeyboardButton("🔗 Updates", url="https://t.me/zerobombing"),
            InlineKeyboardButton("ℹ️ More", callback_data="more")
        ]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    try:
        await query.edit_message_text(
            text=welcome,
            parse_mode=ParseMode.HTML,
            reply_markup=reply_markup,
            disable_web_page_preview=True
        )
    except BadRequest:
        pass


app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("about", about))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, instagram_handler))
app.add_handler(CommandHandler("help", help_command))
app.add_handler(CallbackQueryHandler(more_callback, pattern="^more$"))
app.add_handler(CallbackQueryHandler(back_callback, pattern="^back$"))

print("Bot Started")
app.run_polling()