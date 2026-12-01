import asyncio
import os
import random
from datetime import datetime, timezone

import discord
from discord.ext import commands
from keep_alive import keep_alive

# AYARLAR
TOKEN = os.getenv("TOKEN")
AUTO_ROLE_ID = 1561154510641037362
LOG_CHANNEL_ID = 1561158414631964872
KOLE_USER_ID = 983769091485605888
VOICE_CHANNEL_ID = 1565561538314772540  # Seste duracağı kanalın ID'si

if not TOKEN:
    raise RuntimeError(
        "TOKEN bulunamadi! Render Environment Variables veya yerel ortamda TOKEN degiskenini ayarla."
    )

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.voice_states = True

bot = commands.Bot(command_prefix="!", intents=intents)


# SES KANALINDA SABIT DURMA SISTEMI
async def keep_in_voice():
    await bot.wait_until_ready()
    channel = bot.get_channel(VOICE_CHANNEL_ID)

    if not isinstance(channel, discord.VoiceChannel):
        print(f"Ses kanali bulunamadi veya gecersiz ID: {VOICE_CHANNEL_ID}")
        return

    while not bot.is_closed():
        try:
            vc = channel.guild.voice_client
            if vc is None:
                await channel.connect(reconnect=True, self_mute=False, self_deaf=False)
                print(f"Ses kanalina baglanildi: {channel.name}")
            elif not vc.is_connected():
                await vc.connect(reconnect=True)
                print(f"Ses kanalina yeniden baglanildi: {channel.name}")
            elif vc.channel.id != VOICE_CHANNEL_ID:
                await vc.move_to(channel)
                print(f"Dogru ses kanalina tasindi: {channel.name}")
        except Exception as e:
            print(f"Ses baglanti hatasi: {e}")

        await asyncio.sleep(30)


# LOG SISTEMI
async def send_log(guild, embed):
    if not guild:
        return
    channel = guild.get_channel(LOG_CHANNEL_ID)
    if channel:
        try:
            await channel.send(embed=embed)
        except discord.HTTPException as e:
            print(f"Log gonderilemedi: {e}")


# BOT ACILINCA
@bot.event
async def on_ready():
    try:
        await bot.change_presence(activity=discord.Game(name="Maysa ❤️"))
    except discord.HTTPException as e:
        print(f"Durum guncellenemedi (rate limit olabilir): {e}")

    if not getattr(bot, "_voice_task_started", False):
        bot._voice_task_started = True
        bot.loop.create_task(keep_in_voice())

    print(f"{bot.user} aktif! (ID: {bot.user.id})")


# UYE GIRIS
@bot.event
async def on_member_join(member):
    role = member.guild.get_role(AUTO_ROLE_ID)

    if role:
        try:
            await member.add_roles(role, reason="Otomatik rol")
        except discord.Forbidden:
            print("Otomatik rol verilemedi: Yetki kontrol et.")
        except discord.HTTPException as e:
            print(f"Otomatik rol hatasi: {e}")

    embed = discord.Embed(
        title="Üye Katıldı",
        description=f"{member.mention} sunucuya katıldı.",
        color=discord.Color.green(),
    )
    embed.set_thumbnail(url=member.display_avatar.url)
    await send_log(member.guild, embed)


# UYE CIKIS
@bot.event
async def on_member_remove(member):
    embed = discord.Embed(
        title="Üye Ayrıldı",
        description=f"{member.mention} sunucudan ayrıldı.",
        color=discord.Color.red(),
    )
    embed.set_thumbnail(url=member.display_avatar.url)
    await send_log(member.guild, embed)


# YARDIM
@bot.command(name="yardım")
async def yardim(ctx):
    embed = discord.Embed(
        title="Maysa Komut Listesi",
        color=discord.Color.pink(),
    )
    embed.add_field(
        name="Genel",
        value="`!ping` `!avatar` `!sunucu` `!kullanıcı` `!kaçkişi` `!kaçyaş`",
        inline=False,
    )
    embed.add_field(
        name="Eğlence",
        value="`!zar` `!yazitura` `!rastgele` `!8ball` `!ters` `!ship` `!oylama`",
        inline=False,
    )
    embed.add_field(
        name="Yetkili",
        value="`!temizle` `!sil` `!yaz` `!köle` `!ban` `!kick`",
        inline=False,
    )
    await ctx.send(embed=embed)


# GENEL KOMUTLAR
@bot.command()
async def ping(ctx):
    ms = round(bot.latency * 1000)
    await ctx.send(f"🏓 Pong! `{ms} ms`")


@bot.command()
async def avatar(ctx, member: discord.Member = None):
    member = member or ctx.author
    embed = discord.Embed(title=f"{member.display_name} Avatarı")
    embed.set_image(url=member.display_avatar.url)
    await ctx.send(embed=embed)


@bot.command()
async def sunucu(ctx):
    guild = ctx.guild
    embed = discord.Embed(
        title=guild.name,
        color=discord.Color.blurple(),
    )
    embed.add_field(name="Üye sayısı", value=guild.member_count)
    embed.add_field(name="Oluşturulma", value=guild.created_at.strftime("%d.%m.%Y"))
    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)
    await ctx.send(embed=embed)


@bot.command()
async def kullanıcı(ctx, member: discord.Member = None):
    member = member or ctx.author
    embed = discord.Embed(
        title=f"{member}",
        color=discord.Color.blurple(),
    )
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(name="Kullanıcı ID", value=member.id)
    embed.add_field(name="Hesap tarihi", value=member.created_at.strftime("%d.%m.%Y"))
    embed.add_field(
        name="Sunucuya katılım",
        value=member.joined_at.strftime("%d.%m.%Y") if member.joined_at else "Bilinmiyor",
    )
    await ctx.send(embed=embed)


@bot.command()
async def kaçkişi(ctx):
    await ctx.send(f"👥 Sunucuda **{ctx.guild.member_count}** kişi var.")


@bot.command()
async def kaçyaş(ctx, member: discord.Member = None):
    member = member or ctx.author
    days = (datetime.now(timezone.utc) - member.created_at).days
    await ctx.send(f"📅 {member.mention} hesabı **{days} günlük**.")


# EGLENCE KOMUTLARI
@bot.command()
async def zar(ctx):
    await ctx.send(f"🎲 Gelen zar: **{random.randint(1, 6)}**")


@bot.command()
async def yazitura(ctx):
    await ctx.send(f"🪙 **{random.choice(['Yazı', 'Tura'])}**")


@bot.command()
async def rastgele(ctx, maximum: int = 100):
    if maximum < 1:
        return await ctx.send("En az 1 yazmalısın.")
    await ctx.send(f"🎯 {random.randint(1, maximum)}")


@bot.command(name="8ball")
async def sekizball(ctx, *, soru=""):
    cevaplar = [
        "Kesinlikle!",
        "Bence evet.",
        "Olabilir.",
        "Pek sanmıyorum.",
        "Hayır.",
        "Tekrar sor.",
    ]
    if not soru:
        return await ctx.send("Bir soru yazmalısın.")
    await ctx.send(f"🎱 {random.choice(cevaplar)}")


@bot.command()
async def ters(ctx, *, mesaj):
    await ctx.send(mesaj[::-1])


@bot.command()
async def ship(ctx, kisi1: discord.Member, kisi2: discord.Member):
    oran = random.randint(0, 100)
    await ctx.send(f"💗 {kisi1.mention} + {kisi2.mention} = **%{oran}**")


@bot.command()
async def oylama(ctx, *, soru):
    mesaj = await ctx.send(f"📊 **Oylama:** {soru}")
    await mesaj.add_reaction("👍")
    await mesaj.add_reaction("👎")


# YETKILI KOMUTLARI
@bot.command()
@commands.has_permissions(manage_messages=True)
async def temizle(ctx, miktar: int):
    if miktar < 1 or miktar > 100:
        return await ctx.send("1-100 arasında bir sayı gir.")
    silinen = await ctx.channel.purge(limit=miktar + 1)
    await ctx.send(f"🧹 {len(silinen) - 1} mesaj silindi.", delete_after=5)


@bot.command()
@commands.has_permissions(manage_messages=True)
async def sil(ctx, miktar: int = 1):
    if miktar < 1 or miktar > 100:
        return await ctx.send("1-100 arasında bir sayı gir.")
    silinen = await ctx.channel.purge(limit=miktar + 1)
    await ctx.send(f"🗑️ {len(silinen) - 1} mesaj silindi.", delete_after=5)


@bot.command()
@commands.has_permissions(manage_messages=True)
async def yaz(ctx, *, mesaj):
    await ctx.send(mesaj)


@bot.command()
@commands.has_permissions(manage_messages=True)
async def köle(ctx):
    await ctx.send(f"<@{KOLE_USER_ID}>")


@bot.command()
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member, *, sebep="Sebep belirtilmedi"):
    await member.ban(reason=sebep)
    await ctx.send(f"🔨 {member} yasaklandı. Sebep: {sebep}")


@bot.command()
@commands.has_permissions(kick_members=True)
async def kick(ctx, member: discord.Member, *, sebep="Sebep belirtilmedi"):
    await member.kick(reason=sebep)
    await ctx.send(f"👢 {member} sunucudan atıldı. Sebep: {sebep}")


# HATA MESAJLARI
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("❗ Komut için gerekli bilgileri de yazmalısın. `!yardım`")
    elif isinstance(error, commands.MissingPermissions):
        await ctx.send("⛔ Bu komut için yetkin yok.")
    elif isinstance(error, commands.BadArgument):
        await ctx.send("❗ Kullanıcıyı etiketleyerek tekrar dene.")
    elif isinstance(error, commands.CommandNotFound):
        return
    else:
        print(f"Komut hatası: {error}")


# Botu başlat
keep_alive()
bot.run(TOKEN)