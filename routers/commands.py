from aiogram import Router, types, F
from aiogram.filters import CommandStart

from aiogram.utils.keyboard import InlineKeyboardBuilder, InlineKeyboardButton
from match_finder import find_match, saved_matches
import json


commands_router = Router()

@commands_router.message(CommandStart())
async def handle_commands(message: types.Message):
    await  message.reply("Цей бот потрібен для аналітики матей дота 2")


@commands_router.message()
async def handle_match(message: types.Message, match_id: str = None):
    is_call = match_id is None
    if match_id is None:
        match_id = message.text

    if match_id in saved_matches:
        result = saved_matches[match_id]

    else:
        result = find_match(match_id)

        with open("saved_matches.json", "r", encoding="utf-8") as f:
            data = json.load(f)

        data[str(match_id)] = result

        with open("saved_matches.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    players = result["players"]
    radiant_win = result.get("radiant_win", False)
    duration = result.get("duration", 0)
    minutes = duration // 60
    winner = "🟢 Radiant" if radiant_win else "🔴 Dire"

    dire = []
    radiant = []
    for i, player in enumerate(players):
        if player["team_number"] == 0:
            radiant.append([i, player])

        elif player["team_number"] == 1:
            dire.append([i, player])

    keyboard = InlineKeyboardBuilder()
    keyboard.row(
        InlineKeyboardButton(text="dire",callback_data="."),
        InlineKeyboardButton(text="radiant", callback_data=".")
    )

    for i in range(0, len(radiant)):
        pair = [dire[i], radiant[i]]
        for index, player in pair:
            name = player.get("personaname", "Анонім")
            kills = player.get("kills", 0)
            deaths = player.get("deaths", 0)
            assists = player.get("assists", 0)

            keyboard.add(
                InlineKeyboardButton(
                    text=f"{name} {kills}/{deaths}/{assists}",
                    callback_data=f"player-{match_id}-{index}"
                )
            )

    keyboard.adjust(2)

    if  is_call:
        action = message.reply

    else:
        action = message.edit_text

    await action(
        text=(
            f"🏆 Переможець: <b>{winner}</b>\n"
            f"⏱ Тривалість: {minutes} хв\n\n"
            f"📊 Обери гравця:\n"
        ),
        reply_markup=keyboard.as_markup(),
        parse_mode="html"
    )

@commands_router.callback_query(F.data.startswith("player-"))
async def player_info(callback: types.CallbackQuery):
    prefix, match_id, index = callback.data.split("-")
    index = int(index)

    result = saved_matches.get(match_id)
    if not result:
        result = find_match(match_id)

    player = result["players"][index]

    name = player.get("personaname", "Анонім")
    team = player.get("team_number", "Команду не виявлено")
    kills = player.get("kills", 0)
    deaths = player.get("deaths", 0)
    assists = player.get("assists", 0)
    hero_id = player.get("hero_id", "N/A")
    gpm = player.get("gold_per_min", 0)
    xpm = player.get("xp_per_min", 0)
    hero_damage = player.get("hero_damage", 0)
    tower_damage = player.get("tower_damage", 0)
    last_hits = player.get("last_hits", 0)
    denies = player.get("denies", 0)

    if team == 0:
        team ="Radiant"
    elif team == 1:
        team ="Dire"

    with open("hero.json", "r", encoding="utf-8") as file:
        heroes_fie = json.load(file)
        hero = heroes_fie.get(str(hero_id), "Unknown Hero")

    text = (
        f"👤 {name}\n\n"
        f"🛡 {hero}\n\n"
        f"🏹Team: {team}\n"
        f"⚔ K/D/A: {kills}/{deaths}/{assists}\n"
        f"💰 GPM: {gpm}\n"
        f"📚 XPM: {xpm}\n"
        f"🔥 Hero Damage: {hero_damage}\n"
        f"🏰 Tower Damage: {tower_damage}\n"
        f"🌾 LH/DN: {last_hits}/{denies}\n"
        f"🦸 Hero ID: {hero_id}"
    )

    keyboard = InlineKeyboardBuilder()
    keyboard.button(
        text="⬅ Назад",
        callback_data=f"back-{match_id}"
    )

    await callback.message.edit_text(
        text,
        reply_markup=keyboard.as_markup()
    )

    await callback.answer()


@commands_router.callback_query(F.data.startswith("back-"))
async def back_to_players(callback: types.CallbackQuery):
    prefix, match_id = callback.data.split("-")
    await handle_match(callback.message, match_id=match_id)
    await callback.answer()