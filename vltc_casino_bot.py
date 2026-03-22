# VLTC Casino Discord Bot (Python)
# Full bot code will be added here.

import discord
from discord.ext import commands
import sqlite3
import random
import datetime

# --- CONFIG ---
TOKEN = "YOUR_BOT_TOKEN_HERE"
START_BALANCE = 100

# --- DATABASE SETUP ---
conn = sqlite3.connect('vltc.db')
c = conn.cursor()
c.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, balance INTEGER, last_daily TEXT)")
conn.commit()

def get_balance(user_id):
    c.execute("SELECT balance FROM users WHERE user_id=?", (user_id,))
    data = c.fetchone()
    if data is None:
        c.execute("INSERT INTO users (user_id, balance, last_daily) VALUES (?, ?, ?)", (user_id, START_BALANCE, "none"))
        conn.commit()
        return START_BALANCE
    return data[0]

def update_balance(user_id, amount):
    bal = get_balance(user_id)
    new_bal = bal + amount
    c.execute("UPDATE users SET balance=? WHERE user_id=?", (new_bal, user_id))
    conn.commit()
    return new_bal

# --- BOT SETUP ---
intents = discord.Intents.default()
bot = commands.Bot(command_prefix="/", intents=intents)

# --- COMMANDS ---
@bot.command()
async def balance(ctx):
    bal = get_balance(ctx.author.id)
    await ctx.send(f"💰 **Your Balance:** {bal} VLTC")

@bot.command()
async def daily(ctx):
    user_id = ctx.author.id
    c.execute("SELECT last_daily FROM users WHERE user_id=?", (user_id,))
    last = c.fetchone()

    today = datetime.date.today().isoformat()

    if last and last[0] == today:
        await ctx.send("⏳ You already claimed your daily reward today!")
        return

    update_balance(user_id, 50)
    c.execute("UPDATE users SET last_daily=? WHERE user_id=?", (today, user_id))
    conn.commit()
    await ctx.send("🎁 You claimed **50 VLTC**!")

# --- COINFLIP ---
@bot.command()
async def coinflip(ctx, bet: int):
    bal = get_balance(ctx.author.id)
    if bet <= 0 or bet > bal:
        await ctx.send("Invalid bet.")
        return

    flip = random.choice(["heads", "tails"])
    win = random.choice([True, False])

    if win:
        update_balance(ctx.author.id, bet)
        await ctx.send(f"🪙 Coin landed on **{flip}** — YOU WIN! +{bet} VLTC")
    else:
        update_balance(ctx.author.id, -bet)
        await ctx.send(f"🪙 Coin landed on **{flip}** — You lost {bet} VLTC!")

# --- DICE ---
@bot.command()
async def dice(ctx, bet: int):
    bal = get_balance(ctx.author.id)
    if bet <= 0 or bet > bal:
        await ctx.send("Invalid bet.")
        return

    roll = random.randint(1, 6)
    if roll >= 4:
        update_balance(ctx.author.id, bet)
        await ctx.send(f"🎲 You rolled **{roll}** — WIN! +{bet} VLTC")
    else:
        update_balance(ctx.author.id, -bet)
        await ctx.send(f"🎲 You rolled **{roll}** — Lost {bet} VLTC!")

# --- ROULETTE ---
@bot.command()
async def roulette(ctx, color: str, bet: int):
    bal = get_balance(ctx.author.id)
    if bet <= 0 or bet > bal:
        await ctx.send("Invalid bet.")
        return

    color = color.lower()
    if color not in ["red", "black", "green"]:
        await ctx.send("Color must be red, black, or green.")
        return

    roll = random.randint(1, 100)
    if roll <= 48:
        result = "red"
    elif roll <= 96:
        result = "black"
    else:
        result = "green"

    if result == color:
        multiplier = 14 if color == "green" else 2
        winnings = bet * (multiplier - 1)
        update_balance(ctx.author.id, winnings)
        await ctx.send(f"🎡 It landed on **{result}** — YOU WIN +{winnings} VLTC!")
    else:
        update_balance(ctx.author.id, -bet)
        await ctx.send(f"🎡 It landed on **{result}** — Lost {bet} VLTC!")

# --- START BOT ---
bot.run(TOKEN)
