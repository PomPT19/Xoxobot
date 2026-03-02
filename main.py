import discord
import re
from discord.ext import commands
from datetime import timedelta
from discord.ui import View

# --- ฟังก์ชันช่วยส่ง Embed ยาว (ป้องกันตัวอักษรเกินขีดจำกัด Discord) ---
async def send_long_embed(ctx, title, content, color=discord.Color.blue()):
    MAX_LENGTH = 3800 
    chunks = [content[i:i + MAX_LENGTH] for i in range(0, len(content), MAX_LENGTH)]
    for i, chunk in enumerate(chunks):
        embed = discord.Embed(
            title=f"{title} (หน้า {i+1}/{len(chunks)})",
            description=f"```\n{chunk}\n```",
            color=color
        )
        await ctx.send(embed=embed)

# --- View สำหรับปุ่มกด ---
class CommandMenu(View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="📡 Scan", style=discord.ButtonStyle.primary, custom_id="scan")
    async def scan_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("❓ พิมพ์ `!scan <channel_id>` เพื่อเริ่มสแกน", ephemeral=True)

    @discord.ui.button(label="🔍 Mentions", style=discord.ButtonStyle.secondary, custom_id="mentions")
    async def mentions_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        ctx = await bot.get_context(interaction.message)
        await interaction.response.defer(ephemeral=True)
        await bot.get_command('mentions').callback(ctx)

    @discord.ui.button(label="⏱️ Time", style=discord.ButtonStyle.secondary, custom_id="time")
    async def time_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        ctx = await bot.get_context(interaction.message)
        await interaction.response.defer(ephemeral=True)
        await bot.get_command('time').callback(ctx)

    @discord.ui.button(label="💵 Salary", style=discord.ButtonStyle.success, custom_id="salary")
    async def salary_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        ctx = await bot.get_context(interaction.message)
        await interaction.response.defer(ephemeral=True)
        await bot.get_command('salary').callback(ctx)

# --- ตั้งค่า Bot ---
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix='!', intents=intents)

scanned_messages = []
BOT_COLOR = discord.Color.from_rgb(46, 204, 113) # สีเขียวตามภาพ

@bot.event
async def on_ready():
    print(f'✅ บอท {bot.user.name} พร้อมทำงานแล้ว!')

# --- คำสั่งหลัก: menu (ดึงรูปจากเครื่องมาโชว์) ---
@bot.command()
async def menu(ctx):
    try:
        # ดึงไฟล์รูปจากเครื่อง
        file_author = discord.File("logomedic.png", filename="logomedic.png")
        file_thumb = discord.File("botlogo.png", filename="botlogo.png")
        file_image = discord.File("banner.png", filename="banner.png")
        
        embed = discord.Embed(
            title="Help Me! - Bot Commands",
            description="Bot Commands",
            color=BOT_COLOR
        )
        # อ้างอิงรูปจากไฟล์แนบ
        embed.set_author(name="XoxoBot by Papipz",url= "https://sites.google.com/view/xoxobotbypapipz/%E0%B8%AB%E0%B8%99%E0%B8%B2%E0%B9%81%E0%B8%A3%E0%B8%81", icon_url="attachment://logomedic.png")
        embed.set_thumbnail(url="attachment://botlogo.png")
        embed.set_image(url="attachment://banner.png")
        
        embed.add_field(name="📡 !scan", value="สแกนห้องข้อความ",inline=True)
        embed.add_field(name="🔍 !mentions", value="สรุปคนถูกเรียก ",inline=True)
        embed.add_field(name="⏱️ !time", value="รวมชั่วโมงเวร",inline=True)
        embed.add_field(name="💵 !salary", value="คำนวณเงินเดือน",inline=True)
        embed.add_field(name="คู่มือการใช้งาน", value="ดูคู่มือการใช้งานที่เว็บไซต์ \n คลิกที่ชื่อ `XoxoBot by Papipz` บนหน้าต่าง \n เพื่อเข้าสู่เว็บไซต์",inline=False)
        embed.set_footer(text="สร้างโดย Papipz Devx | ",icon_url="attachment://logomedic.png")

        await ctx.send(files=[file_author, file_thumb, file_image], embed=embed, view=CommandMenu())
    except FileNotFoundError:
        await ctx.send("❌ ไม่พบไฟล์รูป `logomedic.png` หรือ `botlogo.png` หรือ `banner.png` ในโฟลเดอร์บอท")

# --- ฟีเจอร์: Scan ---
@bot.command()
async def scan(ctx, channel_id: int):
    channel = bot.get_channel(channel_id)
    if not channel:
        return await ctx.send("❌ ไม่พบ Channel ID นี้")
    
    global scanned_messages
    scanned_messages = []
    loading = await ctx.send("⌛ กำลังสแกน...")
    
    async for msg in channel.history(limit=2000):
        scanned_messages.append(msg)
        
    embed = discord.Embed(title="✅ สแกนสำเร็จ", description=f"พบทั้งหมด {len(scanned_messages)} ข้อความ", color=discord.Color.green())
    await loading.edit(content=None, embed=embed)

# --- ฟังก์ชันคำนวณเวลา ---
def parse_time_range(text):
    pattern = r"เวลา\s*[:：]?\s*(\d{1,2})[.:](\d{2})\s*-\s*(\d{1,2})[.:](\d{2})"
    matches = re.findall(pattern, text)
    total = 0
    for sh, sm, eh, em in matches:
        try:
            start = timedelta(hours=int(sh), minutes=int(sm))
            end = timedelta(hours=int(eh), minutes=int(em))
            if end < start: end += timedelta(days=1)
            total += (end - start).total_seconds() / 60
        except: continue
    return int(total)

# --- ฟีเจอร์: Time ---
@bot.command()
async def time(ctx):
    if not scanned_messages: return await ctx.send("⚠️ กรุณาสแกนก่อน")
    
    user_time = {}
    for msg in scanned_messages:
        if not msg.mentions: continue
        mins = parse_time_range(msg.content)
        if mins <= 0: continue
        for user in msg.mentions:
            member = ctx.guild.get_member(user.id)
            if member:
                if user.id not in user_time:
                    roles = [r.name for r in member.roles if r.name != "@everyone"]
                    user_time[user.id] = {"name": member.display_name, "role": roles[-1] if roles else "No Role", "mins": 0}
                user_time[user.id]["mins"] += mins

    report = "\n".join([f"**{d['name']}** (`{d['role']}`): {int(d['mins']//60)} ชม. {int(d['mins']%60)} นาที" for d in user_time.values()])
    await send_long_embed(ctx, "⏱️ สรุปเวลาเวร", report, discord.Color.orange())

# --- ฟีเจอร์: Salary ---
@bot.command()
async def salary(ctx):
    if not scanned_messages: return await ctx.send("⚠️ กรุณาสแกนก่อน")
    
    rate = 50000 # กำหนดเรตเท่ากันทุกคนตามโค้ดเดิม
    user_data = {}
    total_pay = 0
    
    for msg in scanned_messages:
        mins = parse_time_range(msg.content)
        if mins <= 0: continue
        for user in msg.mentions:
            if user.id not in user_data:
                user_data[user.id] = {"name": user.display_name, "mins": 0}
            user_data[user.id]["mins"] += mins

    report = ""
    for d in user_data.values():
        pay = int((d['mins'] / 60) * rate)
        total_pay += pay
        report += f"• **{d['name']}**: {pay:,} บาท\n"

    embed = discord.Embed(title="💵 สรุปยอดเงิน", description=report, color=discord.Color.gold())
    embed.add_field(name="💰 รวมทั้งหมด", value=f"**{total_pay:,} บาท**")
    await ctx.send(embed=embed)

# --- ฟีเจอร์: Mentions ---
@bot.command()
async def mentions(ctx):
    if not scanned_messages: return await ctx.send("⚠️ กรุณาสแกนก่อน")
    counts = {}
    for msg in scanned_messages:
        for user in msg.mentions:
            counts[user.display_name] = counts.get(user.display_name, 0) + 1
    
    report = "\n".join([f"• {name}: {c} ครั้ง" for name, c in sorted(counts.items(), key=lambda x: x[1], reverse=True)])
    await send_long_embed(ctx, "🔍 สรุปจำนวน Mentions", report)

# --- รันบอท ---
bot.run('MTM4NDU5MzYzNjIxMzI2MDM5MA.GhLsMV.AUu8Ib7HnLP1dsHVdcwAK66NG0lpzXN4JZNj8I')