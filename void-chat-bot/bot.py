#!/usr/bin/env python3
"""
🤖 VOID CHAT - Gelişmiş Tagger Bot
Çoklu etiketleme özellikli Telegram grup botu
"""

import logging
import json
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)
from telegram.constants import ParseMode

# ─── Logging ───────────────────────────────────────────────────────────────
logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ─── Sabitler ──────────────────────────────────────────────────────────────
TOKEN = "YOUR_BOT_TOKEN_HERE"          # @BotFather'dan aldığın token
DATA_FILE = "tags_data.json"           # Etiket verileri

# ─── Veri Yönetimi ─────────────────────────────────────────────────────────

def load_data() -> dict:
    """JSON dosyasından veriyi yükle."""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"groups": {}}


def save_data(data: dict) -> None:
    """Veriyi JSON dosyasına kaydet."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_group(data: dict, chat_id: int) -> dict:
    """Grup verisini getir, yoksa oluştur."""
    key = str(chat_id)
    if key not in data["groups"]:
        data["groups"][key] = {"tags": {}, "settings": {"prefix": "@"}}
    return data["groups"][key]


# ─── Yardımcı Fonksiyonlar ─────────────────────────────────────────────────

def build_user_mention(user) -> str:
    """Kullanıcı mention stringi oluştur."""
    if user.username:
        return f"@{user.username}"
    return f"[{user.first_name}](tg://user?id={user.id})"


def is_admin(chat_member) -> bool:
    """Kullanıcının admin veya creator olup olmadığını kontrol et."""
    return chat_member.status in ("administrator", "creator")


# ─── Komut İşleyiciler ─────────────────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """🚀 /start - Bot tanıtımı"""
    text = (
        "👾 *VOID TAGGER BOT* aktif!\n\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "📋 *Komut Listesi için:* /help\n"
        "🏷️ *Etiket eklemek için:* /addtag\n"
        "📢 *Etiketlemek için:* /tag\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "Beni grubuna ekle ve etiketleme gücünü keşfet! 🔥"
    )
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """❓ /help - Yardım menüsü"""
    text = (
        "👾 *VOID TAGGER BOT — KOMUTLAR*\n\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "🏷️ *ETİKET YÖNETİMİ*\n"
        "`/addtag <isim> <@user1> <@user2> ...`\n"
        "  → Yeni etiket grubu oluştur\n\n"
        "`/deltag <isim>`\n"
        "  → Etiket grubunu sil _(admin)_\n\n"
        "`/addmember <isim> <@user>`\n"
        "  → Etikete üye ekle\n\n"
        "`/removemember <isim> <@user>`\n"
        "  → Etiketten üye çıkar\n\n"
        "`/tags`\n"
        "  → Tüm etiketleri listele\n\n"
        "`/taginfo <isim>`\n"
        "  → Etiket detaylarını gör\n\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "📢 *ETİKETLEME*\n"
        "`/tag <isim>`\n"
        "  → Tüm üyeleri etiketle\n\n"
        "`/tagall`\n"
        "  → Tüm etiketleri ve üyelerini etiketle\n\n"
        "`/mtag <isim1> <isim2> ...`\n"
        "  → Çoklu etiket grubu etiketle 🔥\n\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "⚙️ *AYARLAR* _(admin)_\n"
        "`/settings`\n"
        "  → Bot ayarlarını görüntüle/değiştir\n\n"
        "`/stats`\n"
        "  → Grup istatistiklerini gör\n"
        "━━━━━━━━━━━━━━━━━━━━━"
    )
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)


async def addtag(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """🏷️ /addtag <isim> <@user1> ... — Etiket oluştur"""
    chat_id = update.effective_chat.id
    user = update.effective_user

    # Grup kontrolü
    if update.effective_chat.type == "private":
        await update.message.reply_text("⚠️ Bu komut sadece gruplarda kullanılabilir!")
        return

    args = context.args
    if not args or len(args) < 1:
        await update.message.reply_text(
            "❌ *Kullanım:* `/addtag <isim> <@user1> <@user2> ...`\n"
            "📌 *Örnek:* `/addtag admin @ahmet @mehmet`",
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    tag_name = args[0].lower()
    members = [m.lstrip("@") for m in args[1:]] if len(args) > 1 else []

    data = load_data()
    group = get_group(data, chat_id)

    if tag_name in group["tags"]:
        await update.message.reply_text(
            f"⚠️ `{tag_name}` etiketi zaten mevcut!\n"
            f"Üye eklemek için: `/addmember {tag_name} @user`",
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    group["tags"][tag_name] = {"members": members, "created_by": user.id}
    save_data(data)

    member_list = "\n".join([f"  • @{m}" for m in members]) if members else "  _(henüz üye yok)_"
    await update.message.reply_text(
        f"✅ *`{tag_name}`* etiketi oluşturuldu!\n\n"
        f"👥 *Üyeler:*\n{member_list}\n\n"
        f"📢 Etiketlemek için: `/tag {tag_name}`",
        parse_mode=ParseMode.MARKDOWN,
    )


async def deltag(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """🗑️ /deltag <isim> — Etiket sil (admin)"""
    chat_id = update.effective_chat.id
    user = update.effective_user

    if update.effective_chat.type == "private":
        await update.message.reply_text("⚠️ Bu komut sadece gruplarda kullanılabilir!")
        return

    # Admin kontrolü
    member = await context.bot.get_chat_member(chat_id, user.id)
    if not is_admin(member):
        await update.message.reply_text("🔒 Bu komut sadece adminler tarafından kullanılabilir!")
        return

    args = context.args
    if not args:
        await update.message.reply_text(
            "❌ *Kullanım:* `/deltag <isim>`",
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    tag_name = args[0].lower()
    data = load_data()
    group = get_group(data, chat_id)

    if tag_name not in group["tags"]:
        await update.message.reply_text(f"❌ `{tag_name}` adında bir etiket bulunamadı!", parse_mode=ParseMode.MARKDOWN)
        return

    del group["tags"][tag_name]
    save_data(data)
    await update.message.reply_text(f"🗑️ *`{tag_name}`* etiketi silindi!", parse_mode=ParseMode.MARKDOWN)


async def addmember(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """➕ /addmember <etiket> <@user> — Etikete üye ekle"""
    chat_id = update.effective_chat.id

    if update.effective_chat.type == "private":
        await update.message.reply_text("⚠️ Bu komut sadece gruplarda kullanılabilir!")
        return

    args = context.args
    if len(args) < 2:
        await update.message.reply_text(
            "❌ *Kullanım:* `/addmember <etiket> <@user1> <@user2> ...`",
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    tag_name = args[0].lower()
    new_members = [m.lstrip("@") for m in args[1:]]

    data = load_data()
    group = get_group(data, chat_id)

    if tag_name not in group["tags"]:
        await update.message.reply_text(f"❌ `{tag_name}` adında bir etiket bulunamadı!", parse_mode=ParseMode.MARKDOWN)
        return

    existing = set(group["tags"][tag_name]["members"])
    added = []
    skipped = []

    for m in new_members:
        if m in existing:
            skipped.append(m)
        else:
            existing.add(m)
            added.append(m)

    group["tags"][tag_name]["members"] = list(existing)
    save_data(data)

    msg = f"✅ *`{tag_name}`* etiketine eklendi:\n"
    if added:
        msg += "\n".join([f"  ➕ @{m}" for m in added])
    if skipped:
        msg += f"\n\n⚠️ Zaten mevcut:\n" + "\n".join([f"  • @{m}" for m in skipped])

    await update.message.reply_text(msg, parse_mode=ParseMode.MARKDOWN)


async def removemember(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """➖ /removemember <etiket> <@user> — Etiketten üye çıkar"""
    chat_id = update.effective_chat.id

    if update.effective_chat.type == "private":
        await update.message.reply_text("⚠️ Bu komut sadece gruplarda kullanılabilir!")
        return

    args = context.args
    if len(args) < 2:
        await update.message.reply_text(
            "❌ *Kullanım:* `/removemember <etiket> <@user>`",
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    tag_name = args[0].lower()
    remove_users = [m.lstrip("@") for m in args[1:]]

    data = load_data()
    group = get_group(data, chat_id)

    if tag_name not in group["tags"]:
        await update.message.reply_text(f"❌ `{tag_name}` adında bir etiket bulunamadı!", parse_mode=ParseMode.MARKDOWN)
        return

    existing = set(group["tags"][tag_name]["members"])
    removed = [m for m in remove_users if m in existing]
    not_found = [m for m in remove_users if m not in existing]

    group["tags"][tag_name]["members"] = list(existing - set(remove_users))
    save_data(data)

    msg = f"✅ *`{tag_name}`* etiketinden çıkarıldı:\n"
    if removed:
        msg += "\n".join([f"  ➖ @{m}" for m in removed])
    if not_found:
        msg += f"\n\n⚠️ Bulunamadı:\n" + "\n".join([f"  • @{m}" for m in not_found])

    await update.message.reply_text(msg, parse_mode=ParseMode.MARKDOWN)


async def tags_list(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """📋 /tags — Tüm etiketleri listele"""
    chat_id = update.effective_chat.id

    if update.effective_chat.type == "private":
        await update.message.reply_text("⚠️ Bu komut sadece gruplarda kullanılabilir!")
        return

    data = load_data()
    group = get_group(data, chat_id)

    if not group["tags"]:
        await update.message.reply_text(
            "📭 Henüz hiç etiket oluşturulmamış!\n"
            "Oluşturmak için: `/addtag <isim> @user1 @user2`",
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    lines = ["📋 *VOID CHAT — ETİKET LİSTESİ*\n━━━━━━━━━━━━━━━━━━━━━"]
    for name, info in group["tags"].items():
        count = len(info["members"])
        lines.append(f"🏷️ `{name}` — {count} üye")

    lines.append("━━━━━━━━━━━━━━━━━━━━━")
    lines.append(f"📊 Toplam: *{len(group['tags'])}* etiket")
    lines.append("📢 Kullanım: `/tag <isim>` veya `/mtag isim1 isim2`")

    await update.message.reply_text("\n".join(lines), parse_mode=ParseMode.MARKDOWN)


async def taginfo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """🔍 /taginfo <isim> — Etiket detayları"""
    chat_id = update.effective_chat.id

    args = context.args
    if not args:
        await update.message.reply_text("❌ *Kullanım:* `/taginfo <isim>`", parse_mode=ParseMode.MARKDOWN)
        return

    tag_name = args[0].lower()
    data = load_data()
    group = get_group(data, chat_id)

    if tag_name not in group["tags"]:
        await update.message.reply_text(f"❌ `{tag_name}` adında bir etiket bulunamadı!", parse_mode=ParseMode.MARKDOWN)
        return

    info = group["tags"][tag_name]
    members = info["members"]
    member_list = "\n".join([f"  • @{m}" for m in members]) if members else "  _(henüz üye yok)_"

    await update.message.reply_text(
        f"🏷️ *ETİKET: `{tag_name}`*\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👥 *Üye Sayısı:* {len(members)}\n\n"
        f"*Üyeler:*\n{member_list}\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📢 Etiketlemek: `/tag {tag_name}`",
        parse_mode=ParseMode.MARKDOWN,
    )


async def tag(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """📢 /tag <isim> [mesaj] — Etiket üyelerini etiketle"""
    chat_id = update.effective_chat.id

    if update.effective_chat.type == "private":
        await update.message.reply_text("⚠️ Bu komut sadece gruplarda kullanılabilir!")
        return

    args = context.args
    if not args:
        await update.message.reply_text(
            "❌ *Kullanım:* `/tag <etiket_ismi> [mesaj]`\n"
            "📌 *Örnek:* `/tag admin toplantı vakti!`",
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    tag_name = args[0].lower()
    custom_msg = " ".join(args[1:]) if len(args) > 1 else ""

    data = load_data()
    group = get_group(data, chat_id)

    if tag_name not in group["tags"]:
        await update.message.reply_text(f"❌ `{tag_name}` adında bir etiket bulunamadı!", parse_mode=ParseMode.MARKDOWN)
        return

    members = group["tags"][tag_name]["members"]
    if not members:
        await update.message.reply_text(f"⚠️ `{tag_name}` etiketinde hiç üye yok!", parse_mode=ParseMode.MARKDOWN)
        return

    mentions = " ".join([f"@{m}" for m in members])
    caller = build_user_mention(update.effective_user)

    header = f"📢 *`{tag_name}`* etiketi çağrıldı! — {caller}\n"
    if custom_msg:
        header += f"💬 _{custom_msg}_\n"
    header += "━━━━━━━━━━━━━━━━━━━━━\n"

    full_msg = header + mentions

    # Telegram mesaj limiti 4096 karakter — uzunsa böl
    if len(full_msg) <= 4096:
        await update.message.reply_text(full_msg, parse_mode=ParseMode.MARKDOWN)
    else:
        await update.message.reply_text(header, parse_mode=ParseMode.MARKDOWN)
        # Üyeleri chunk'lara böl
        chunk_size = 20
        for i in range(0, len(members), chunk_size):
            chunk = members[i:i + chunk_size]
            await update.message.reply_text(" ".join([f"@{m}" for m in chunk]))


async def mtag(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """🔥 /mtag <isim1> <isim2> ... — Çoklu etiket etiketle"""
    chat_id = update.effective_chat.id

    if update.effective_chat.type == "private":
        await update.message.reply_text("⚠️ Bu komut sadece gruplarda kullanılabilir!")
        return

    args = context.args
    if not args:
        await update.message.reply_text(
            "❌ *Kullanım:* `/mtag <etiket1> <etiket2> ...`\n"
            "📌 *Örnek:* `/mtag admin moderator vip`",
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    data = load_data()
    group = get_group(data, chat_id)
    caller = build_user_mention(update.effective_user)

    all_members = set()
    found_tags = []
    not_found_tags = []

    for tag_name in args:
        tag_name = tag_name.lower()
        if tag_name in group["tags"]:
            found_tags.append(tag_name)
            all_members.update(group["tags"][tag_name]["members"])
        else:
            not_found_tags.append(tag_name)

    if not all_members:
        msg = "⚠️ Belirtilen etiketlerde hiç üye bulunamadı!\n"
        if not_found_tags:
            msg += f"❌ Bulunamayan etiketler: {', '.join(not_found_tags)}"
        await update.message.reply_text(msg)
        return

    tag_labels = " + ".join([f"`{t}`" for t in found_tags])
    header = (
        f"🔥 *Çoklu Etiket:* {tag_labels}\n"
        f"👤 *Çağıran:* {caller}\n"
        f"👥 *Toplam:* {len(all_members)} üye\n"
    )
    if not_found_tags:
        header += f"⚠️ Bulunamadı: {', '.join(not_found_tags)}\n"
    header += "━━━━━━━━━━━━━━━━━━━━━\n"

    mentions = " ".join([f"@{m}" for m in all_members])
    full_msg = header + mentions

    if len(full_msg) <= 4096:
        await update.message.reply_text(full_msg, parse_mode=ParseMode.MARKDOWN)
    else:
        await update.message.reply_text(header, parse_mode=ParseMode.MARKDOWN)
        members_list = list(all_members)
        chunk_size = 20
        for i in range(0, len(members_list), chunk_size):
            chunk = members_list[i:i + chunk_size]
            await update.message.reply_text(" ".join([f"@{m}" for m in chunk]))


async def tagall(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """📣 /tagall — Tüm etiketlerin tüm üyelerini etiketle"""
    chat_id = update.effective_chat.id
    user = update.effective_user

    if update.effective_chat.type == "private":
        await update.message.reply_text("⚠️ Bu komut sadece gruplarda kullanılabilir!")
        return

    # Admin kontrolü (tagall güçlü bir komut)
    member = await context.bot.get_chat_member(chat_id, user.id)
    if not is_admin(member):
        await update.message.reply_text("🔒 `/tagall` sadece adminler tarafından kullanılabilir!", parse_mode=ParseMode.MARKDOWN)
        return

    data = load_data()
    group = get_group(data, chat_id)

    if not group["tags"]:
        await update.message.reply_text("📭 Henüz hiç etiket oluşturulmamış!")
        return

    all_members = set()
    for tag_info in group["tags"].values():
        all_members.update(tag_info["members"])

    if not all_members:
        await update.message.reply_text("⚠️ Hiçbir etikette üye bulunamadı!")
        return

    caller = build_user_mention(user)
    header = (
        f"📣 *TÜM GRUP ETİKETLENDİ!*\n"
        f"👤 *Admin:* {caller}\n"
        f"👥 *Toplam:* {len(all_members)} benzersiz üye\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
    )

    mentions = " ".join([f"@{m}" for m in all_members])
    full_msg = header + mentions

    if len(full_msg) <= 4096:
        await update.message.reply_text(full_msg, parse_mode=ParseMode.MARKDOWN)
    else:
        await update.message.reply_text(header, parse_mode=ParseMode.MARKDOWN)
        members_list = list(all_members)
        for i in range(0, len(members_list), 20):
            chunk = members_list[i:i + 20]
            await update.message.reply_text(" ".join([f"@{m}" for m in chunk]))


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """📊 /stats — Grup istatistikleri"""
    chat_id = update.effective_chat.id

    if update.effective_chat.type == "private":
        await update.message.reply_text("⚠️ Bu komut sadece gruplarda kullanılabilir!")
        return

    data = load_data()
    group = get_group(data, chat_id)

    total_tags = len(group["tags"])
    total_members_all = sum(len(v["members"]) for v in group["tags"].values())
    unique_members = len(set(m for v in group["tags"].values() for m in v["members"]))

    largest_tag = max(group["tags"].items(), key=lambda x: len(x[1]["members"]), default=None)

    msg = (
        "📊 *VOID CHAT — BOT İSTATİSTİKLERİ*\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        f"🏷️ Toplam Etiket: *{total_tags}*\n"
        f"👥 Toplam Üye Kaydı: *{total_members_all}*\n"
        f"🔑 Benzersiz Kullanıcı: *{unique_members}*\n"
    )
    if largest_tag:
        msg += f"🏆 En Büyük Etiket: *`{largest_tag[0]}`* ({len(largest_tag[1]['members'])} üye)\n"
    msg += "━━━━━━━━━━━━━━━━━━━━━"

    await update.message.reply_text(msg, parse_mode=ParseMode.MARKDOWN)


async def settings_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """⚙️ /settings — Ayarlar paneli (inline keyboard)"""
    chat_id = update.effective_chat.id
    user = update.effective_user

    if update.effective_chat.type == "private":
        await update.message.reply_text("⚠️ Bu komut sadece gruplarda kullanılabilir!")
        return

    member = await context.bot.get_chat_member(chat_id, user.id)
    if not is_admin(member):
        await update.message.reply_text("🔒 Ayarlar sadece adminler tarafından değiştirilebilir!")
        return

    keyboard = [
        [
            InlineKeyboardButton("📋 Etiketleri Gör", callback_data=f"settings_tags_{chat_id}"),
            InlineKeyboardButton("📊 İstatistikler", callback_data=f"settings_stats_{chat_id}"),
        ],
        [
            InlineKeyboardButton("🗑️ Tüm Etiketleri Sil", callback_data=f"settings_clearall_{chat_id}"),
        ],
        [InlineKeyboardButton("❌ Kapat", callback_data="settings_close")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "⚙️ *VOID TAGGER — AYARLAR*\n━━━━━━━━━━━━━━━━━━━━━",
        reply_markup=reply_markup,
        parse_mode=ParseMode.MARKDOWN,
    )


async def settings_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Inline keyboard callback handler"""
    query = update.callback_query
    await query.answer()

    data_str = query.data

    if data_str == "settings_close":
        await query.edit_message_text("⚙️ Ayarlar kapatıldı.")
        return

    if data_str.startswith("settings_tags_"):
        chat_id = int(data_str.split("_")[-1])
        data = load_data()
        group = get_group(data, chat_id)
        if not group["tags"]:
            await query.edit_message_text("📭 Henüz hiç etiket yok.")
            return
        lines = ["📋 *ETİKET LİSTESİ*\n━━━━━━━━━━━━━━━━━━━━━"]
        for name, info in group["tags"].items():
            lines.append(f"🏷️ `{name}` — {len(info['members'])} üye")
        await query.edit_message_text("\n".join(lines), parse_mode=ParseMode.MARKDOWN)

    elif data_str.startswith("settings_stats_"):
        chat_id = int(data_str.split("_")[-1])
        data = load_data()
        group = get_group(data, chat_id)
        total_tags = len(group["tags"])
        unique_members = len(set(m for v in group["tags"].values() for m in v["members"]))
        await query.edit_message_text(
            f"📊 *İSTATİSTİKLER*\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"🏷️ Etiket: *{total_tags}*\n"
            f"👥 Benzersiz Üye: *{unique_members}*",
            parse_mode=ParseMode.MARKDOWN,
        )

    elif data_str.startswith("settings_clearall_"):
        chat_id = int(data_str.split("_")[-1])
        # Onay butonu göster
        keyboard = [
            [
                InlineKeyboardButton("✅ Evet, Sil!", callback_data=f"confirm_clearall_{chat_id}"),
                InlineKeyboardButton("❌ Vazgeç", callback_data="settings_close"),
            ]
        ]
        await query.edit_message_text(
            "⚠️ *DİKKAT!* Tüm etiketler silinecek. Emin misin?",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode=ParseMode.MARKDOWN,
        )

    elif data_str.startswith("confirm_clearall_"):
        chat_id = int(data_str.split("_")[-1])
        data = load_data()
        group = get_group(data, chat_id)
        count = len(group["tags"])
        group["tags"] = {}
        save_data(data)
        await query.edit_message_text(f"🗑️ *{count}* etiket silindi!", parse_mode=ParseMode.MARKDOWN)


# ─── Hata İşleyici ─────────────────────────────────────────────────────────

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.error("Hata oluştu: %s", context.error)


# ─── Main ───────────────────────────────────────────────────────────────────

def main() -> None:
    app = Application.builder().token(TOKEN).build()

    # Komutlar
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("addtag", addtag))
    app.add_handler(CommandHandler("deltag", deltag))
    app.add_handler(CommandHandler("addmember", addmember))
    app.add_handler(CommandHandler("removemember", removemember))
    app.add_handler(CommandHandler("tags", tags_list))
    app.add_handler(CommandHandler("taginfo", taginfo))
    app.add_handler(CommandHandler("tag", tag))
    app.add_handler(CommandHandler("mtag", mtag))
    app.add_handler(CommandHandler("tagall", tagall))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("settings", settings_cmd))

    # Callback
    app.add_handler(CallbackQueryHandler(settings_callback))

    # Hata
    app.add_error_handler(error_handler)

    logger.info("🤖 VOID Tagger Bot başlatılıyor...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
