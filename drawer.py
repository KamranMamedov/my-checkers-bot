from PIL import Image, ImageDraw, ImageFont
import engine

# Константы
CELL_SIZE = 60
BOARD_SIZE = CELL_SIZE * 8
LABEL_SPACE = 30 
FULL_SIZE = BOARD_SIZE + LABEL_SPACE * 2

def draw_board(board_data, output_file="board.png", captured_pieces=None):
    # Если captured_pieces — список координат, например [(4, 4), (2, 2)]
    # Мы нарисуем эти шашки, но пометим как "битые"
    
    image = Image.new("RGB", (FULL_SIZE, FULL_SIZE), "#D2B48C")
    draw = ImageDraw.Draw(image)
    board_x = LABEL_SPACE
    board_y = LABEL_SPACE

    # Рисуем сетку клеток
    for row in range(8):
        for col in range(8):
            color = "#EAD0AF" if (row + col) % 2 == 0 else "#936C4C"
            x1 = board_x + col * CELL_SIZE
            y1 = board_y + row * CELL_SIZE
            x2 = x1 + CELL_SIZE
            y2 = y1 + CELL_SIZE
            draw.rectangle([x1, y1, x2, y2], fill=color)

    # Рисуем шашки (включая "битые")
    for row in range(8):
        for col in range(8):
            cell = board_data[row][col]
            if cell != 0:
                x = board_x + col * CELL_SIZE
                y = board_y + row * CELL_SIZE
                p = 10 
                
                fill_color = "white" if cell in [1, 3] else "black"
                outline_color = "gray" if cell in [1, 3] else "white"
                
                # Основное тело шашки
                draw.ellipse([x+p, y+p, x+CELL_SIZE-p, y+CELL_SIZE-p], fill=fill_color, outline=outline_color, width=2)
                
                # Если это дамка
                if cell in [3, 4]:
                    cp = 20 
                    draw.ellipse([x+cp, y+cp, x+CELL_SIZE-cp, y+CELL_SIZE-cp], fill="gold")

                # --- Визуализация "БИТОЙ" шашки ---
                if captured_pieces and (row, col) in captured_pieces:
                    cp = 15 # padding for the cross
                    # Жирный красный крестик поверх шашки
                    draw.line([x+cp, y+cp, x+CELL_SIZE-cp, y+CELL_SIZE-cp], fill="red", width=5)
                    draw.line([x+cp, y+CELL_SIZE-cp, x+CELL_SIZE-cp, y+cp], fill="red", width=5)

    # Добавляем разметку
    try:
        font = ImageFont.truetype("arial.ttf", 20)
    except:
        font = ImageFont.load_default()

    cols = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h']
    for i, col in enumerate(cols):
        text_x = board_x + i * CELL_SIZE + CELL_SIZE // 2 - 5
        draw.text((text_x, 5), col.upper(), fill="black", font=font)
        draw.text((text_x, FULL_SIZE - 25), col.upper(), fill="black", font=font)

    rows = ['8', '7', '6', '5', '4', '3', '2', '1']
    for i, row in enumerate(rows):
        text_y = board_y + i * CELL_SIZE + CELL_SIZE // 2 - 10
        draw.text((5, text_y), row, fill="black", font=font)
        draw.text((FULL_SIZE - 25, text_y), row, fill="black", font=font)

    image.save(output_file)

if __name__ == "__main__":
    # Тест: создаем доску и пометим одну шашку битой
    test_board = engine.get_initial_board()
    # "Сыграем" в уме, что белые сходили f3-e4, а черные с b6-c5 и сейчас битьё
    test_board[4][4] = 1 # Белая на e4
    test_board[5][5] = 2 # Черная на f5
    draw_board(test_board, "board_capture.png", captured_pieces=[(5, 5)])
    print("Создан файл board_capture.png с битой шашкой.")
    