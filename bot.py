import discord
from discord.ext import commands
from discord.ui import Button, View, Modal, TextInput
import os
from flask import Flask
from threading import Thread

# Keep-Alive system
app = Flask('')
@app.route('/')
def home(): return "Bot is Online!"
def run(): app.run(host='0.0.0.0', port=8080)
Thread(target=run).start()

TOKEN = os.environ.get('TOKEN')
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

server_data = {}

def get_data(guild_id):
    if guild_id not in server_data:
        server_data[guild_id] = {
            "song": "", "artist": "", "hint": "", "img": "", 
            "req_channel": None, "color": 0xbde0cc
        }
    return server_data[guild_id]

class GuessModal(Modal, title='☁️ Submit your Answer'):
    song_ans = TextInput(label='Song Name', placeholder="Enter song name here")
    artist_ans = TextInput(label='Artist Name', placeholder="Enter artist name here")

    async def on_submit(self, interaction: discord.Interaction):
        data = get_data(interaction.guild_id)
        if self.song_ans.value.strip().lower() == data["song"].lower() and \
           self.artist_ans.value.strip().lower() == data["artist"].lower():
            await interaction.response.send_message("✅ Correct! I've notified the admin.", ephemeral=True)
            channel = bot.get_channel(data["req_channel"])
            if channel:
                await channel.send(f"💌 {interaction.user.name} guessed correctly!")
        else:
            await interaction.response.send_message("❌ Incorrect, try again!", ephemeral=True)

@bot.command()
@commands.has_permissions(administrator=True)
async def setchannel(ctx):
    get_data(ctx.guild.id)["req_channel"] = ctx.channel.id
    await ctx.send("✅ Notification channel set!")

@bot.command()
@commands.has_permissions(administrator=True)
async def setgame(ctx, song: str, artist: str, hint: str = "-", img_url: str = "-"):
    data = get_data(ctx.guild.id)
    data.update({
        "song": song, 
        "artist": artist, 
        "hint": hint if hint != "-" else "ไม่มีคำใบ้", 
        "img": img_url if img_url != "-" else ""
    })
    await ctx.send(f"✅ Game setup complete! (Song: {song}, Artist: {artist})")

@bot.command()
@commands.has_permissions(administrator=True)
async def setcolor(ctx, hex_color: str):
    get_data(ctx.guild.id)["color"] = int(hex_color.lstrip('#'), 16)
    await ctx.send(f"✅ Color updated!")

@bot.command()
@commands.has_permissions(administrator=True)
async def panel(ctx):
    data = get_data(ctx.guild.id)
    embed = discord.Embed(
        title="✨ ꒰ ♡ บรีฟ 🍮 ฟอร์ม ♡ ꒱",
        description=(
            "ประเภทฟอร์ม\n♡ :\n\n"
            "โล่ง & รก\n♡ :\n\n"
            "อิโมจิ\n♡ :\n\n"
            "เพิ่มเติม\n♡ :\n\n"
            "ข้อความ\n♡ :"
        ),
        color=data.get('color', 0xbde0cc)
    )
    if data['img']: embed.set_image(url=data['img'])
    
    view = View(timeout=None)
    view.add_item(Button(label="ตอบหลังจุด", style=discord.ButtonStyle.secondary, custom_id="guess_btn"))
    await ctx.send(embed=embed, view=view)

@bot.event
async def on_interaction(interaction):
    if interaction.type == discord.InteractionType.component and interaction.data["custom_id"] == "guess_btn":
        await interaction.response.send_modal(GuessModal())

bot.run(TOKEN)