from pyrogram import Client, filters
import os
import json
import string
import random

BOT_TOKEN = "PASTE_YOUR_TOKEN_HERE"

SESSION = "filesharebot"
DB_FILE = "database.json"

if not os.path.exists(DB_FILE):
    with open(DB_FILE, "w") as f:
        json.dump({}, f)

def load_db():
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_db(db):
    with open(DB_FILE, "w") as f:
        json.dump(db, f, indent=4)

def generate_id():
    return "".join(random.choices(string.ascii_letters + string.digits, k=8))

app = Client(
    SESSION,
    bot_token=BOT_TOKEN,
    api_id=27446002,
    api_hash="6de7577e28661a211d980f3c5da77834"
)

upload_sessions = {}

@app.on_message(filters.command("start"))
async def start_handler(client, message):
    args = message.text.split()
    if len(args) > 1:
        file_id = args[1]
        db = load_db()
        if file_id not in db:
            await message.reply("❌ Link expired or not found.")
            return
        files = db[file_id]
        await message.reply(f"📦 Restoring {len(files)} files...")
        for f in files:
            if f["type"] == "photo":
                await message.reply_photo(f["file_id"])
            elif f["type"] == "video":
                await message.reply_video(f["file_id"])
            elif f["type"] == "document":
                await message.reply_document(f["file_id"])
        return
    await message.reply("📤 Welcome! Send /upload to begin uploading multiple files.")

@app.on_message(filters.command("upload"))
async def upload_handler(client, message):
    user = message.from_user.id
    upload_sessions[user] = []
    await message.reply("📥 Upload mode enabled. Send all files.
When finished, send /done.")

@app.on_message(filters.command("done"))
async def done_handler(client, message):
    user = message.from_user.id
    if user not in upload_sessions or len(upload_sessions[user]) == 0:
        await message.reply("❌ You haven't uploaded any files.")
        return
    files = upload_sessions[user]
    db = load_db()
    link_id = generate_id()
    db[link_id] = files
    save_db(db)
    bot_username = (await app.get_me()).username
    link = f"https://t.me/{bot_username}?start={link_id}"
    await message.reply(f"✅ Upload complete!
Total files: {len(files)}

🔗 Your link:
{link}")
    del upload_sessions[user]

@app.on_message(filters.media)
async def save_file_handler(client, message):
    user = message.from_user.id
    if user not in upload_sessions:
        return
    file_info = None
    if message.photo:
        file_info = {"type": "photo", "file_id": message.photo.file_id}
    elif message.video:
        file_info = {"type": "video", "file_id": message.video.file_id}
    elif message.document:
        file_info = {"type": "document", "file_id": message.document.file_id}
    if file_info:
        upload_sessions[user].append(file_info)
        await message.reply(f"📦 {len(upload_sessions[user])} files saved.")

app.run()
