import random
from dotenv import load_dotenv
import discord
from discord.ext import commands
import json
import os
from server import keep_alive


load_dotenv()
token = os.getenv("DISCORD_TOKEN")
intents = discord.Intents.all()

bot = commands.Bot(command_prefix="!", intents=intents)

def get_users_role(member: discord.Member):
    roles = []
    for role in member.roles:
        if role != "@everyone":
            roles.append(role)

    return roles

def do_fight(user, user_roles, ennemy, ennemy_roles, puissance):
    # Initialiser les rangs des combattants
    fighters_ranks = {"user": None, "ennemy": None}
    fighters_powers = {"user": None, "ennemy": None}

    # Trouver le rang de l'utilisateur
    for user_role in user_roles:
        for role in puissance:
            if user_role.id == role["id"]:
                fighters_ranks["user"] = role["name"]
                print(f"{user} est {fighters_ranks["user"]}")
                fighters_powers["user"] = role["rang"]

    # Trouver le rang et la puissance de l'ennemi de l'utilisateur
    for ennemy_role in ennemy_roles:
        for role in puissance:
            if ennemy_role.id == role["id"]:
                fighters_ranks["ennemy"] = role["name"]
                print(f"{ennemy} est {fighters_ranks["ennemy"]}")
                fighters_powers["ennemy"] = role["rang"]

    # Trouver la puissance de l'utilisateur
    print(type(fighters_powers["user"]))
    if type(fighters_powers["user"]) is list:
        user_power = random.randint(fighters_powers["user"][0], fighters_powers["user"][1])

    else:
        user_power = fighters_powers["user"]

    # Trouver la puissance de l'utilisateur
    if type(fighters_powers["ennemy"]) is list:
        print("list")
        ennemy_power = random.randint(fighters_powers["user"][0], fighters_powers["user"][1])

    else:
        print("int")
        ennemy_power = fighters_powers["ennemy"]
    print(ennemy_power)

    # Déterminer le gagnant
    if user_power > ennemy_power:
        winner = user.name
        loser = ennemy.name

    elif ennemy_power > user_power:
        winner = ennemy.name
        loser = user.name

    else:
        result = random.randint(1, 2)
        if result == 1:
            winner = user.name
            loser = ennemy.name

        else:
            winner = ennemy.name
            loser = user.name

    return {"winner": winner, "loser": loser}

# Créer une commande /
@bot.hybrid_command()
async def say_something(ctx, message: str):
    await ctx.send(message)

@bot.hybrid_command()
async def fight(ctx: commands.Context, ennemy: discord.Member):
    print("Commande reçue")
    # Récupérer le fichier de puissance
    print("\n---------- Récupération des puissances des rangs ----------")
    with open("puissance.json", "r") as puissance_file:
        puissance = json.load(puissance_file)
        puissance_file.close()

    print("Puissances des rangs récupérées")
    print(f"Puissances des rangs : {puissance}")

    # Récupérer des infos
    print("\n---------- Récupération des informations ----------")
    user = ctx.author

    # Rôles utilisateurs
    user_roles = get_users_role(member=user)
    user_roles_names = []
    for user_role in user_roles:
        user_roles_names.append(user_role.name)

    # Rôles ennemi
    ennemy_roles = get_users_role(member=ennemy)
    ennemy_roles_names = []
    for ennemy_role in ennemy_roles:
        ennemy_roles_names.append(ennemy_role.name)

    combat_type = ""
    print(f"User : {user}\nRôles de l'utilisateur : {user_roles}\nNoms des rôles de l'utilisateur : {user_roles_names}"
          f"\nEnnemi : {ennemy}\nRôles de l'ennemi : {ennemy_roles}\nNoms des rôles de l'ennemi : {ennemy_roles_names}"
          )

    # Déterminer le type de combat
    print("\n---------- Détermination du type de combats ----------")
    if user == ennemy:
        print("L'utilisateur ne peut pas se suicider.")
        await ctx.send("Vous ne pouvez pas vous suicider.")
        return

    elif "Pourfendeur" in user_roles_names and "Pourfendeur" in ennemy_roles_names:
        print("Il est interdit pour deux pourfendeurs de s'affronter.\nCombat impossible.")
        await ctx.send("Il est interdit pour deux pourfendeurs de s'affronter.")
        return

    elif "Démon" in user_roles_names and "Démon" in ennemy_roles_names:
        fight_type = "du Duel de sang"
        print(f"Type de combat : Duel de sang")

    else:
        fight_type = "de l'Affrontement"
        print("Type de combat : Affrontement")


    # Faire le combat et déclarer le vainqueur
    print("\n---------- Combat en cours ----------")
    fight_results = do_fight(user=user, user_roles=user_roles, ennemy=ennemy, ennemy_roles=ennemy_roles,
                             puissance=puissance)
    await ctx.send(
        f"**Résultats {fight_type} :**\nGagnant : {fight_results["winner"]}\nPerdant : {fight_results["loser"]}"
    )


@bot.event
async def on_ready():
    print("Lancement du serveur web")
    keep_alive()
    print("Serveur web lancé !")
    print(f"Connected as {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"{len(synced)} commande.s synchronisée.s")

    except Exception as e:
        print(e)


bot.run(token=token)
