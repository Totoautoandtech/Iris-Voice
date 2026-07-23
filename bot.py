

import asyncio
import os
import uuid

import discord
from discord import app_commands
from discord.ext import commands

try:
    import edge_tts
except ImportError:
    raise SystemExit(
        "\nModule 'edge_tts' introuvable.\n"
        "Installe les dépendances avec :\n"
        "    pip install discord.py edge-tts --break-system-packages\n"
    )

TOKEN = os.environ.get("DISCORD_TOKEN", "TON_TOKEN_ICI")

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voix_generees")
os.makedirs(OUTPUT_DIR, exist_ok=True)

VOICES = {
    "Denise (Femme, FR)": "fr-FR-DeniseNeural",
    "Henri (Homme, FR)": "fr-FR-HenriNeural",
    "Vivienne (Femme, FR)": "fr-FR-VivienneMultilingualNeural",
    "Remy (Homme, FR)": "fr-FR-RemyMultilingualNeural",
    "Sylvie (Femme, FR-CA)": "fr-CA-SylvieNeural",
    "Antoine (Homme, FR-CA)": "fr-CA-AntoineNeural",
}

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    try:
        synced = await bot.tree.sync()
        print(f"{len(synced)} commande(s) synchronisée(s).")
    except Exception as e:
        print(f"Erreur de synchronisation : {e}")
    print(f"Connecté en tant que {bot.user} — prêt à générer des voix.")


@bot.tree.command(name="voix", description="Génère une voix IA à partir d'un texte")
@app_commands.describe(
    texte="Le texte à convertir en voix",
    voix="La voix à utiliser",
    vitesse="Vitesse en % (-50 à +50, défaut 0)",
)
@app_commands.choices(
    voix=[app_commands.Choice(name=label, value=code) for label, code in VOICES.items()]
)
async def voix(
    interaction: discord.Interaction,
    texte: str,
    voix: app_commands.Choice[str] = None,
    vitesse: int = 0,
):
    if len(texte) > 2000:
        await interaction.response.send_message(
            "Texte trop long (max 2000 caractères).", ephemeral=True
        )
        return

    vitesse = max(-50, min(50, vitesse))
    voice_code = voix.value if voix else list(VOICES.values())[0]
    rate = f"{'+' if vitesse >= 0 else ''}{vitesse}%"

    await interaction.response.defer(thinking=True)

    filename = f"{uuid.uuid4().hex}.mp3"
    filepath = os.path.join(OUTPUT_DIR, filename)

    try:
        communicate = edge_tts.Communicate(texte, voice_code, rate=rate)
        await communicate.save(filepath)

        await interaction.followup.send(
            content=f"🎙️ Voix générée ({voix.name if voix else 'voix par défaut'})",
            file=discord.File(filepath, filename="voix.mp3"),
        )
    except Exception as e:
        await interaction.followup.send(f"Erreur lors de la génération : {e}")
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)


if __name__ == "__main__":
    if TOKEN == "TON_TOKEN_ICI":
        raise SystemExit(
            "\nAjoute ton token Discord dans la variable DISCORD_TOKEN, "
            "ou remplace TON_TOKEN_ICI directement dans le fichier.\n"
        )
    bot.run(TOKEN)
