import asyncio
import random
import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder
import engine, drawer

TOKEN = "8573964792:AAHt46lGOfG4LRIfpQ_K8Y6gMdliZr17kOI"
bot = Bot(token=TOKEN)
dp = Dispatcher()

# СЛОВАРЬ ДЛЯ ХРАНЕНИЯ ИГР (ключ - id пользователя, значение - его доска)
user_games = {}

# --- КНОПКИ ---
def get_main_menu():
    builder = ReplyKeyboardBuilder()
    builder.row(types.KeyboardButton(text="Старт 🎮"))
    builder.row(types.KeyboardButton(text="Помощь 📚"), types.KeyboardButton(text="Спасибо разработчику ❤️"))
    return builder.as_markup(resize_keyboard=True)

def get_surrender_button():
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="🏳️ Сдаюсь", callback_data="surrender"))
    return builder.as_markup()

# --- ОБРАБОТЧИКИ ---
@dp.message(Command("start"))
async def start_command(message: types.Message):
    await message.answer("Привет! Я бот для игры в шашки. Выбери действие:", reply_markup=get_main_menu())

@dp.message(F.text == "Помощь 📚")
async def help_handler(message: types.Message):
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="Открыть правила на Википедии 🔗", url="https://ru.wikipedia.org/wiki/Русские_шашки"))
    await message.answer("Нажми на кнопку ниже, чтобы перейти к правилам:", reply_markup=builder.as_markup())

@dp.message(F.text == "Спасибо разработчику ❤️")
async def thanks_handler(message: types.Message):
    await message.answer(" Взаимно! За то что ты тестируешь мою игру я могу дать тебе 100 $ 😊")

@dp.message(F.text == "Старт 🎮")
async def start_game(message: types.Message):
    user_id = message.from_user.id
    user_games[user_id] = engine.get_initial_board()
    
    file_name = f"board_{user_id}.png"
    drawer.draw_board(user_games[user_id], file_name)
    await message.answer_photo(types.FSInputFile(file_name), caption="Игра началась! Твой ход (например, c3-d4):")

@dp.callback_query(F.data == "surrender")
async def process_surrender(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    user_games[user_id] = engine.get_initial_board() # Сброс игры для этого юзера
    
    try:
        await callback.message.answer_photo(
            types.FSInputFile("loss.png"), 
            caption="Ничего страшного! 😉\nНажми 'Старт', чтобы попробовать снова.", 
            reply_markup=get_main_menu()
        )
    except:
        await callback.message.answer("Игра окончена. Ты сдался! 🏳️", reply_markup=get_main_menu())
    await callback.answer()

# --- ГЛАВНАЯ ЛОГИКА ---
@dp.message()
async def handle_game_move(message: types.Message):
    user_id = message.from_user.id
    
    # Если пользователь еще не нажал Старт
    if user_id not in user_games:
        if '-' in message.text:
            await message.answer("Сначала нажми кнопку 'Старт 🎮'!")
        return

    if '-' not in message.text: return
    
    try:
        start_s, end_s = message.text.lower().split('-')
        start_p, end_p = engine.parse_move(start_s), engine.parse_move(end_s)
        
        current_board = user_games[user_id]
        all_valid = engine.get_valid_moves(current_board, 1)
        has_caps = any(abs(m[0][0] - m[1][0]) == 2 for m in all_valid)

        if (start_p, end_p) in all_valid:
            # 1. Твой ход
            is_cap = abs(start_p[0] - end_p[0]) == 2
            temp_file = f"temp_{user_id}.png"
            final_file = f"board_{user_id}.png"

            if is_cap:
                cap_pos = ((start_p[0]+end_p[0])//2, (start_p[1]+end_p[1])//2)
                drawer.draw_board(current_board, temp_file, captured_pieces=[cap_pos])
                await message.answer_photo(types.FSInputFile(temp_file), caption="Ты бьешь...")
                await asyncio.sleep(1)
            
            make_move(current_board, start_p, end_p)
            
            # Если нужно бить дальше (серия ударов игрока)
            if is_cap and engine.get_captures(current_board, end_p[0], end_p[1]):
                drawer.draw_board(current_board, final_file)
                await message.answer_photo(types.FSInputFile(final_file), caption="Обязательно бей дальше! ⚔️")
                return

            # 2. Ход бота
            while True:
                black_moves = engine.get_valid_moves(current_board, 2)
                if not black_moves: break
                move = random.choice(black_moves)
                b_is_cap = abs(move[0][0] - move[1][0]) == 2
                
                if b_is_cap:
                    b_cap_pos = ((move[0][0]+move[1][0])//2, (move[0][1]+move[1][1])//2)
                    drawer.draw_board(current_board, temp_file, captured_pieces=[b_cap_pos])
                    await message.answer_photo(types.FSInputFile(temp_file), caption="Я бью...")
                    await asyncio.sleep(1)
                
                make_move(current_board, move[0], move[1])
                
                if b_is_cap and engine.get_captures(current_board, move[1][0], move[1][1]): 
                    continue
                break

            # 3. Итог
            w, b = engine.count_pieces(current_board)
            drawer.draw_board(current_board, final_file)
            cap = f"Белых: {w}, Черных: {b}"
            
            if w <= 2: 
                cap = "Черные победили! 🏆"
                user_games.pop(user_id) # Удаляем игру после завершения
            elif b <= 2: 
                cap = "Ты победил! 🎉"
                user_games.pop(user_id)
            
            await message.answer_photo(types.FSInputFile(final_file), caption=cap, reply_markup=get_surrender_button())
        
        else:
            if has_caps:
                await message.answer("Ты обязан бить! Проверь доску внимательнее. ⚔️")
            else:
                await message.answer("Недопустимый ход! Проверь координаты или правила. ❌")
    except Exception as e:
        print(f"Error: {e}")

def make_move(board, start, end):
    r1, c1 = start
    r2, c2 = end
    board[r2][c2] = board[r1][c1]
    board[r1][c1] = 0
    if abs(r1 - r2) == 2:
        board[(r1+r2)//2][(c1+c2)//2] = 0

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
    

