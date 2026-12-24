
from PIL import Image, ImageDraw, ImageFont

# =========================
# 基本設定
# =========================
WIDTH, HEIGHT = 900, 320
BG_COLOR = "white"

TITLE_COLOR = "black"
TEXT_COLOR = "black"
INPUT_COLOR = "blue"
OUTPUT_COLOR = "red"
BOX_OUTLINE = "black"
ARROW_COLOR = "gray"

# キュー本体
QUEUE_X = 300
QUEUE_Y = 130
CELL_W = 70
CELL_H = 60
QUEUE_CAPACITY = 3

# マーカーの中心の高さ
CENTER_Y = QUEUE_Y + CELL_H // 2
MARKER_RADIUS = 16

# 入力値・出力値の位置
INPUT_X = 780
OUTPUT_X = 100

# 矢印
LEFT_ARROW_START = (260, CENTER_Y)
LEFT_ARROW_END = (180, CENTER_Y)

RIGHT_ARROW_START = (720, CENTER_Y)
RIGHT_ARROW_END = (600, CENTER_Y)

# フォント
font_title = ImageFont.load_default(size=25)
font_text = ImageFont.load_default(size=17)
font_value = ImageFont.load_default(size=20)


# =========================
# 文字を中央に描画
# =========================
def draw_center_text(draw, center_x, center_y, text, font, color):
    draw.text(
        (center_x, center_y),
        text,
        font=font,
        fill=color,
        anchor="mm"
    )


# =========================
# 矢印描画
# =========================
def draw_arrow(draw, start, end, color="gray", width=3):
    draw.line([start, end], fill=color, width=width)

    x1, y1 = start
    x2, y2 = end

    # 左向き矢印
    draw.line(
        [(x2, y2), (x2 + 12, y2 - 8)],
        fill=color,
        width=width
    )
    draw.line(
        [(x2, y2), (x2 + 12, y2 + 8)],
        fill=color,
        width=width
    )


# =========================
# 丸いマーカーの描画
# x, y は円の中心座標
# =========================
def draw_marker(draw, x, y, value, color):
    r = MARKER_RADIUS

    draw.ellipse(
        (x - r, y - r, x + r, y + r),
        fill=color
    )

    draw_center_text(
        draw, x, y, value, font_value, "white"
    )


# =========================
# キューの各セルの中心X座標
# =========================
def get_cell_center(index):
    return QUEUE_X + index * CELL_W + CELL_W / 2


# =========================
# キュー本体の描画
# =========================
def draw_queue(draw, queue_data, hide_first=False):

    # タイトル
    draw_center_text(
        draw,
        WIDTH / 2,
        45,
        "Queue (FIFO)",
        font_title,
        TITLE_COLOR
    )

    for i in range(QUEUE_CAPACITY):
        x1 = QUEUE_X + i * CELL_W
        x2 = x1 + CELL_W

        draw.rectangle(
            (x1, QUEUE_Y, x2, QUEUE_Y + CELL_H),
            outline=BOX_OUTLINE,
            width=2
        )

        # dequeue中は先頭の値を非表示
        if i < len(queue_data) and not (hide_first and i == 0):
            draw_center_text(
                draw,
                get_cell_center(i),
                CENTER_Y,
                queue_data[i],
                font_value,
                TEXT_COLOR
            )

    # 左側の矢印
    draw_arrow(draw, LEFT_ARROW_START, LEFT_ARROW_END)
    draw_center_text(
        draw, 220, 200, "dequeue", font_text, TEXT_COLOR
    )

    # 右側の矢印
    draw_arrow(draw, RIGHT_ARROW_START, RIGHT_ARROW_END)
    draw_center_text(
        draw, 660, 200, "enqueue", font_text, TEXT_COLOR
    )


# =========================
# 1フレーム生成
# =========================
def make_frame(
    queue_data,
    operation="",
    input_value=None,
    output_value=None,
    moving_marker=None,
    hide_first=False
):
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_COLOR)
    draw = ImageDraw.Draw(img)

    # 固定のキューを描く
    draw_queue(draw, queue_data, hide_first)

    # 入力・出力ラベルの位置は固定
    draw_center_text(
        draw, OUTPUT_X, 115,
        "Output", font_text, OUTPUT_COLOR
    )
    draw_center_text(
        draw, INPUT_X, 115,
        "Input", font_text, INPUT_COLOR
    )

    # 入力マーカー
    if input_value is not None:
        draw_marker(
            draw, INPUT_X, CENTER_Y,
            input_value, INPUT_COLOR
        )

    # 出力マーカー
    if output_value is not None:
        draw_marker(
            draw, OUTPUT_X, CENTER_Y,
            output_value, OUTPUT_COLOR
        )

    # 移動中のマーカー
    if moving_marker is not None:
        draw_marker(
            draw,
            moving_marker["x"],
            moving_marker["y"],
            moving_marker["value"],
            moving_marker["color"]
        )

    # 操作名
    draw_center_text(
        draw,
        WIDTH / 2,
        265,
        f"Operation: {operation}",
        font_text,
        TEXT_COLOR
    )

    return img


# =========================
# 座標を滑らかに移動させる
# =========================
def interpolate_positions(start, end, steps):
    x1, y1 = start
    x2, y2 = end

    for i in range(steps):
        t = i / (steps - 1)

        # イージング：移動開始と終了を滑らかに
        t = t * t * (3 - 2 * t)

        x = x1 + (x2 - x1) * t
        y = y1 + (y2 - y1) * t

        yield x, y


# =========================
# GIFのフレーム管理
# =========================
frames = []
durations = []
queue = []


def add_frame(img, duration=100):
    frames.append(img)
    durations.append(duration)


# =========================
# 0. 初期状態
# =========================
add_frame(
    make_frame(queue, operation="Start"),
    duration=1000
)


# =========================
# 1～3. enqueue(A, B, C)
# =========================
for value in ["A", "B", "C"]:

    operation = f"enqueue({value})"

    # 移動先は次の空きセル
    target_x = get_cell_center(len(queue))

    # 操作開始時の入力値
    add_frame(
        make_frame(
            queue,
            operation=operation,
            input_value=value
        ),
        duration=500
    )

    # 右から左へ水平移動
    for x, y in interpolate_positions(
        (INPUT_X, CENTER_Y),
        (target_x, CENTER_Y),
        18
    ):
        add_frame(
            make_frame(
                queue,
                operation=operation,
                moving_marker={
                    "value": value,
                    "x": x,
                    "y": y,
                    "color": INPUT_COLOR
                }
            ),
            duration=65
        )

    # キューに値を追加
    queue.append(value)

    add_frame(
        make_frame(queue, operation=operation),
        duration=700
    )


# =========================
# 4. dequeue() でAを取り出す
# =========================
operation = "dequeue()"

# 先頭の値
output = queue[0]

add_frame(
    make_frame(queue, operation=operation),
    duration=600
)

# Aを左へ移動する
for x, y in interpolate_positions(
    (get_cell_center(0), CENTER_Y),
    (OUTPUT_X, CENTER_Y),
    18
):
    add_frame(
        make_frame(
            queue,
            operation=operation,
            hide_first=True,
            moving_marker={
                "value": output,
                "x": x,
                "y": y,
                "color": OUTPUT_COLOR
            }
        ),
        duration=65
    )

# 実際に先頭を削除
removed_value = queue.pop(0)

# BとCが残る
add_frame(
    make_frame(
        queue,
        operation=operation,
        output_value=removed_value
    ),
    duration=1800
)


# =========================
# GIF保存
# =========================
frames[0].save(
    "queue_fifo.gif",
    save_all=True,
    append_images=frames[1:],
    duration=durations,
    loop=0,
    optimize=False
)

print("queue_fifo.gif を保存しました。")
