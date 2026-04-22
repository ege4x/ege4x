import asyncio
import logging
import random
from typing import List

from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message, ChatMember

from bot import create_bot_and_dispatcher
from config import load_settings
from database import Database

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("void-chat-bot")

router = Router(name="tagger-router")

settings = load_settings()
database = Database(settings.database_path)


async def init_db():
    await database.create_tables()


@router.message()
async def save_user_handler(message: Message) -> None:
    """Grup mesajlarını dinle ve kullanıcıları veritabanına kaydet"""
    if not message.chat or message.chat.type not in ["group", "supergroup"]:
        return

    if not message.from_user:
        return

    user = message.from_user
    try:
        existing_user = await database.get_user(user.id)
        if not existing_user:
            await database.add_user(
                user_id=user.id,
                username=user.username,
                first_name=user.first_name,
                last_name=user.last_name
            )
    except Exception as e:
        logger.error(f"Error saving user {user.id}: {e}")


@router.message(Command("start"))
async def start_handler(message: Message) -> None:
    text = (
        "🌌 <b>Void Chat Tagger Bot</b> 🌌\n\n"
        "Çoklu Etiketleme Komutları:\n"
        "• /tag - Tüm üyeleri etiketle\n"
        "• /tag 5 - 5 rastgele üye etiketle\n"
        "• /tag random - Rastgele üye etiketle\n"
        "• /tag @username - Özel üye etiketle\n"
        "• /tag_admin - Sadece adminleri etiketle\n"
        "• /ship - Rastgele shipping\n"
        "• /help - Yardım"
    )
    await message.answer(text)


@router.message(Command("help"))
async def help_handler(message: Message) -> None:
    text = (
        "🌟 <b>Void Chat Tagger Bot Yardım</b> 🌟\n\n"
        "Bu bot grup üyelerini gelişmiş şekilde etiketlemenizi sağlar.\n\n"
        "Çoklu Etiketleme Komutları:\n"
        "• /tag - Tüm grup üyelerini etiketler\n"
        "• /tag 5 - 5 rastgele üyeyi etiketler\n"
        "• /tag random - Rastgele bir üyeyi etiketler\n"
        "• /tag @username - Spesifik kullanıcıyı etiketler\n"
        "• /tag_admin - Sadece yöneticileri etiketler\n"
        "• /tag_online - Çevrimiçi üyeleri etiketler (geliştiriliyor)\n\n"
        "Shipping Komutları:\n"
        "• /ship - Rastgele iki üyeyi ship eder\n"
        "• /ship @user1 @user2 - Belirli iki üyeyi ship eder\n\n"
        "Özellikler:\n"
        "• Gelişmiş emoji desteği\n"
        "• Admin kontrolü\n"
        "• Rastgele etiketleme\n"
        "• Özel kullanıcı etiketleme\n"
        "• Eğlenceli shipping özelliği\n"
        "• Kullanıcı veritabanı\n"
        "• Asenkron işlemler"
    )
    await message.answer(text)


@router.message(Command("tag"))
async def tag_all_handler(message: Message, command: CommandObject) -> None:
    if not message.chat or message.chat.type not in ["group", "supergroup"]:
        await message.answer("Bu komut sadece gruplarda kullanılabilir.")
        return

    # Check if user is admin
    chat_member = await message.bot.get_chat_member(message.chat.id, message.from_user.id)
    if chat_member.status not in ["administrator", "creator"]:
        await message.answer("Bu komutu kullanmak için yönetici olmalısınız.")
        return

    args = (command.args or "").strip()

    try:
        # Tüm üyeler
        if not args or args == "all":
            await tag_all_members(message)
        # Rastgele sayı
        elif args.isdigit():
            count = int(args)
            if count < 1 or count > 50:
                await message.answer("Etiket sayısı 1-50 arasında olmalıdır.")
                return
            await tag_random_members(message, count)
        # Rastgele bir kişi
        elif args == "random":
            await tag_random_members(message, 1)
        # Spesifik kullanıcı
        elif args.startswith("@"):
            username = args[1:]  # @ işaretini kaldır
            await tag_specific_user(message, username)
        else:
            await message.answer(
                "Kullanım:\n"
                "• /tag - Tüm üyeler\n"
                "• /tag 5 - 5 rastgele üye\n"
                "• /tag random - Rastgele bir üye\n"
                "• /tag @username - Spesifik kullanıcı"
            )

    except Exception as e:
        logger.error(f"Error in tag handler: {e}")
        await message.answer("Etiketleme sırasında hata oluştu.")


async def tag_all_members(message: Message) -> None:
    """Tüm üyeleri etiketle"""
    users = await database.get_all_users()
    if not users:
        await message.answer("Henüz kayıtlı üye bulunmuyor. Biraz sohbet edin ki üyeler kaydedilsin.")
        return

    # Build tag message
    tag_message = "🌌 <b>Void Chat Genel Etiket</b> 🌌\n\n"
    mentions = []

    for user in users[:50]:  # Limit to 50
        if user.username:
            mentions.append(f"@{user.username}")
        else:
            mentions.append(f'<a href="tg://user?id={user.id}">{user.first_name or "Kullanıcı"}</a>')

    tag_message += " ".join(mentions)
    tag_message += "\n\n💫 Tüm üyeler etiketlendi!"

    await message.answer(tag_message, disable_web_page_preview=True)


async def tag_random_members(message: Message, count: int) -> None:
    """Rastgele üyeleri etiketle"""
    users = await database.get_all_users()
    if not users:
        await message.answer("Henüz kayıtlı üye bulunmuyor.")
        return

    if len(users) < count:
        count = len(users)

    selected_users = random.sample(users, count)

    # Build tag message
    emoji = random.choice(["🎲", "🎯", "🎪", "🎨", "🎭", "🎪", "🎯"])
    tag_message = f"{emoji} <b>Void Chat Rastgele Etiket ({count} kişi)</b> {emoji}\n\n"
    mentions = []

    for user in selected_users:
        if user.username:
            mentions.append(f"@{user.username}")
        else:
            mentions.append(f'<a href="tg://user?id={user.id}">{user.first_name or "Kullanıcı"}</a>')

    tag_message += " ".join(mentions)
    tag_message += f"\n\n🎲 {count} rastgele üye etiketlendi!"

    await message.answer(tag_message, disable_web_page_preview=True)


async def tag_specific_user(message: Message, username: str) -> None:
    """Spesifik kullanıcıyı etiketle"""
    users = await database.get_all_users()
    target_user = None

    for user in users:
        if user.username and user.username.lower() == username.lower():
            target_user = user
            break

    if not target_user:
        await message.answer(f"@{username} kullanıcısı bulunamadı.")
        return

    emoji = random.choice(["👤", "🎯", "⭐", "💫", "🌟", "✨"])
    tag_message = f"{emoji} <b>Void Chat Özel Etiket</b> {emoji}\n\n"

    if target_user.username:
        tag_message += f"@{target_user.username}"
    else:
        tag_message += f'<a href="tg://user?id={target_user.id}">{target_user.first_name or "Kullanıcı"}</a>'

    tag_message += "\n\n🎯 Özel etiket gönderildi!"

    await message.answer(tag_message, disable_web_page_preview=True)


@router.message(Command("tag_admin"))
async def tag_admin_handler(message: Message) -> None:
    if not message.chat or message.chat.type not in ["group", "supergroup"]:
        await message.answer("Bu komut sadece gruplarda kullanılabilir.")
        return

    # Check if user is admin
    chat_member = await message.bot.get_chat_member(message.chat.id, message.from_user.id)
    if chat_member.status not in ["administrator", "creator"]:
        await message.answer("Bu komutu kullanmak için yönetici olmalısınız.")
        return

    try:
        admins = []
        async for member in message.bot.get_chat_administrators(message.chat.id):
            if not member.user.is_bot:
                admins.append(member)

        if not admins:
            await message.answer("Yönetici bulunamadı.")
            return

        # Build tag message
        tag_message = "👑 <b>Void Chat Admin Etiket</b> 👑\n\n"
        mentions = []

        for admin in admins:
            user = admin.user
            if user.username:
                mentions.append(f"@{user.username}")
            else:
                mentions.append(f'<a href="tg://user?id={user.id}">{user.first_name}</a>')

        tag_message += " ".join(mentions)
        tag_message += "\n\n⚡ Tüm yöneticiler etiketlendi!"

        await message.answer(tag_message, disable_web_page_preview=True)

    except Exception as e:
        logger.error(f"Error in tag_admin: {e}")
        await message.answer("Yöneticiler etiketlenirken hata oluştu.")


@router.message(Command("ship"))
async def ship_handler(message: Message, command: CommandObject) -> None:
    if not message.chat or message.chat.type not in ["group", "supergroup"]:
        await message.answer("Bu komut sadece gruplarda kullanılabilir.")
        return

    args = (command.args or "").strip()

    try:
        if not args:
            # Rastgele shipping
            await ship_random_users(message)
        else:
            # Belirli kullanıcıları parse et
            usernames = args.split()
            if len(usernames) == 2 and all(user.startswith('@') for user in usernames):
                user1 = usernames[0][1:]  # @ işaretini kaldır
                user2 = usernames[1][1:]  # @ işaretini kaldır
                await ship_specific_users(message, user1, user2)
            else:
                await message.answer(
                    "Kullanım:\n"
                    "• /ship - Rastgele shipping\n"
                    "• /ship @user1 @user2 - Belirli iki kullanıcıyı ship et"
                )

    except Exception as e:
        logger.error(f"Error in ship handler: {e}")
        await message.answer("Shipping sırasında hata oluştu.")


async def ship_random_users(message: Message) -> None:
    """Rastgele iki kullanıcıyı ship et"""
    users = await database.get_all_users()
    if len(users) < 2:
        await message.answer("Shipping için en az 2 üye gerekli.")
        return

    # İki farklı kullanıcı seç
    user1, user2 = random.sample(users, 2)

    await send_ship_message(message, user1, user2, is_random=True)


async def ship_specific_users(message: Message, username1: str, username2: str) -> None:
    """Belirli iki kullanıcıyı ship et"""
    users = await database.get_all_users()

    user1 = None
    user2 = None

    for user in users:
        if user.username and user.username.lower() == username1.lower():
            user1 = user
        if user.username and user.username.lower() == username2.lower():
            user2 = user

    if not user1:
        await message.answer(f"@{username1} kullanıcısı bulunamadı.")
        return
    if not user2:
        await message.answer(f"@{username2} kullanıcısı bulunamadı.")
        return

    if user1.id == user2.id:
        await message.answer("Kendinle ship edemezsin! 😂")
        return

    await send_ship_message(message, user1, user2, is_random=False)


async def send_ship_message(message: Message, user1, user2, is_random: bool = False) -> None:
    """Shipping mesajını gönder"""
    # Rastgele shipping mesajları ve emojiler
    ship_messages = [
        "💕 Mükemmel bir çift! 💕",
        "🌹 Romantik bir aşk hikayesi! 🌹",
        "💖 Kalpler uyumlu! 💖",
        "🌟 Yıldızlar altında aşk! 🌟",
        "💑 İdeal bir eşleşme! 💑",
        "🌈 Renkli bir aşk! 🌈",
        "💘 Aşk okları uçuştu! 💘",
        "🌸 Çiçekler açtı! 🌸",
        "💓 Kalpler çarpıyor! 💓",
        "🌺 Tropikal aşk! 🌺"
    ]

    ship_emojis = ["💕", "🌹", "💖", "🌟", "💑", "🌈", "💘", "🌸", "💓", "🌺"]
    heart_emojis = ["❤️", "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "💔", "❣️"]

    selected_message = random.choice(ship_messages)
    ship_emoji = random.choice(ship_emojis)
    heart_emoji = random.choice(heart_emojis)

    # Kullanıcı adlarını al
    name1 = user1.username or user1.first_name or "Kullanıcı1"
    name2 = user2.username or user2.first_name or "Kullanıcı2"

    # Shipping yüzdesi hesapla (eğlenceli olsun diye)
    ship_percentage = random.randint(10, 100)

    ship_message = f"{ship_emoji} <b>Void Chat Shipping</b> {ship_emoji}\n\n"

    if is_random:
        ship_message += f"🎲 <b>Rastgele Eşleşme!</b>\n\n"

    ship_message += f"👤 {name1}\n"
    ship_message += f"{heart_emoji} {ship_percentage}% {heart_emoji}\n"
    ship_message += f"👤 {name2}\n\n"
    ship_message += f"{selected_message}\n\n"

    # Compatibility bar
    filled = ship_percentage // 10
    empty = 10 - filled
    bar = "█" * filled + "░" * empty
    ship_message += f"📊 Uyumluluk: {bar} {ship_percentage}%"

    await message.answer(ship_message)


async def main():
    await init_db()
    bot, dp = await create_bot_and_dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())