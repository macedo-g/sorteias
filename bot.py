import discord
from discord.ext import commands
from discord import app_commands
import random
from dotenv import load_dotenv
import os

intents = discord.Intents.default()
intents.members = True
intents.voice_states = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Bot online: {bot.user}")

@bot.tree.command(name="sortear", description="Sorteia um time de 5 pessoas do canal de voz")
@app_commands.describe(tamanho="Quantas pessoas no time (padrão: 5)", excluir="Pessoas a serem excluídas do sorteio (separado por vírgula)")
async def sortear(interaction: discord.Interaction, tamanho: int = 5, excluir: str = ""):
    # Pega o canal de voz do usuário que chamou o comando
    if not interaction.user.voice or not interaction.user.voice.channel:
        await interaction.response.send_message("Você precisa estar em um canal de voz!", ephemeral=True)
        return

    canal = interaction.user.voice.channel
    membros = [m for m in canal.members if not m.bot]

    if len(membros) < tamanho:
        await interaction.response.send_message(
            f"Precisam de pelo menos {tamanho} pessoas no canal. Tem só {len(membros)}.",
            ephemeral=True
        )
        return

    # Exclui os membros especificados
    if excluir:
        nomes_excluir = [nome.strip().lower() for nome in excluir.split(",")]
        membros = [m for m in membros if m.display_name.lower() not in nomes_excluir]

        if len(membros) < tamanho:
            await interaction.response.send_message(
                f"Após excluir os membros, não há pessoas suficientes para formar um time de {tamanho}.",
                ephemeral=True
            )
            return
    time = random.sample(membros, tamanho)
    banco = [m for m in membros if m not in time]
    bancoString = "\n".join(f"• {m.display_name}" for m in banco) if banco else "Nenhum"
    nomes = "\n".join(f"• {m.display_name}" for m in time)
    footer = f"Banco de reservas:\n{bancoString}\n\nSorteado do canal: {canal.name}"

    embed = discord.Embed(
        title=f"🎲 Time sorteado ({tamanho} pessoas)",
        description=nomes,
        color=discord.Color.blurple()
    )
    embed.set_footer(text=footer)
    await interaction.response.send_message(embed=embed)

load_dotenv()
bot.run(os.getenv("discord_token"))