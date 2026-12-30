#!/usr/bin/env python3
import os
import asyncio
import discord
from discord.ext import commands

BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN", "MTU4Nzg5ODg2ODEwNjc5NzEwOQ.GkSnkz.1QPURvRi-PnlGlwHYLwOWvkKRz67602xV5s7dc")
VOICE_CHANNEL_ID = 1587073887454367975  # <-- SESLİ KANAL ID'Nİ BURAYA YAZ

intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True

bot = commands.Bot(command_prefix="!", intents=intents)
AFK_CONNECTIONS: dict[int, discord.VoiceClient] = {}

async def connect_to_channel(channel):
    guild = channel.guild
    existing = AFK_CONNECTIONS.get(guild.id)
    if existing and existing.is_connected():
        if existing.channel and existing.channel.id == channel.id:
            return existing
        await existing.move_to(channel)
        return existing
    try:
        vc = await channel.connect(self_deaf=True, self_mute=True, timeout=30)
        AFK_CONNECTIONS[guild.id] = vc
        return vc
    except Exception as e:
        print(f"[!] Bağlantı hatası: {e}")
        return None

@bot.event
async def on_ready():
    print(f"[+] {bot.user} olarak giriş yapıldı.")
    channel = bot.get_channel(VOICE_CHANNEL_ID)
    if isinstance(channel, discord.VoiceChannel):
        vc = await connect_to_channel(channel)
        if vc:
            print(f"[+] Otomatik AFK: {channel.name}")
    else:
        print(f"[!] Kanal bulunamadı: {VOICE_CHANNEL_ID}")

@bot.event
async def on_voice_state_update(member, before, after):
    if member.id != bot.user.id:
        return
    if before.channel and not after.channel:
        AFK_CONNECTIONS.pop(member.guild.id, None)
        await asyncio.sleep(2)
        channel = bot.get_channel(VOICE_CHANNEL_ID)
        if isinstance(channel, discord.VoiceChannel):
            await connect_to_channel(channel)
            print(f"[+] Yeniden bağlanıldı: {channel.name}")

@bot.command(name="katil")
@commands.has_permissions(manage_channels=True)
async def katil(ctx, *, kanal_adi=None):
    if not kanal_adi:
        if isinstance(ctx.author.voice.channel, discord.VoiceChannel):
            channel = ctx.author.voice.channel
        else:
            await ctx.send("Kanal adı ver veya önce bir sesli kanala gir.")
            return
    else:
        channel = discord.utils.find(
            lambda c: isinstance(c, discord.VoiceChannel) and c.name.lower() == kanal_adi.lower(),
            ctx.guild.voice_channels)
        if not channel:
            await ctx.send(f"`{kanal_adi}` adında sesli kanal bulunamadı.")
            return
    vc = await connect_to_channel(channel)
    await ctx.send(f"AFK bağlandı: **{channel.name}**" if vc else "Bağlanamadım.")

@bot.command(name="cik")
@commands.has_permissions(manage_channels=True)
async def cik(ctx):
    vc = AFK_CONNECTIONS.pop(ctx.guild.id, None)
    if vc and vc.is_connected():
        await vc.disconnect()
        await ctx.send("AFK bağlantısı kesildi.")
    else:
        await ctx.send("Zaten bağlı değilim.")

@bot.command(name="durum")
async def durum(ctx):
    vc = AFK_CONNECTIONS.get(ctx.guild.id)
    if vc and vc.is_connected():
        await ctx.send(f"AFK kanalı: **{vc.channel.name}**")
    else:
        await ctx.send("Şu an bir sesli kanalda değilim.")

if __name__ == "__main__":
    bot.run(BOT_TOKEN)
