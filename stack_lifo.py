
from PIL import Image, ImageDraw, ImageFont

# =========================
# 基本設定
# =========================
WIDTH, HEIGHT = 900, 360
BG_COLOR = "white"

TITLE_COLOR = "black"
TEXT_COLOR = "black"
INPUT_COLOR = "blue"
OUTPUT_COLOR = "red"
BOX_OUTLINE = "black"
ARROW_COLOR = "gray"

# =========================
# スタックの設定
# =========================
STACK_X = 415
STACK_Y = 110
CELL_W = 70
CELL_H = 50
STACK_CAPACITY = 3

STACK_CENTER_X = STACK_X + CELL_W // 2

# マーカーの設定
MARKER_RADIUS = 16

# 入力値・出力値の位置
INPUT_X = 610
OUTPUT_X = 290
MARKER_Y = 80

# スタックの入り口
ENTRY_X = STACK_CENTER_X
ENTRY_Y = 80

# フォント
font_title = ImageFont.load_default(size=25)
font_text = ImageFont.load_default(size=17)
font_value = ImageFont.load_default(size=20)


# =========================
# 文字を中央に描画
# =========================
def draw_center_text(draw, x, y, text, font, color):
    draw.text(
        (x, y),
        text,
        font=font,
        fill=color,
        anchor="mm"
    )


# =========================
# マーカーを描画
# =========================
def draw_marker(draw, x, y, value, color):
    r = MARKER_RADIUS

    draw.ellipse(
        (x-r, y-r, x+r, y+r),
        fill=color
    )

    draw_center_text(
        draw, x, y, value,
        font_value, "white"
    )


# =========================
# 矢印を描画
# =========================
def draw_arrow(draw, start, end, color="gray", width=3):
    draw.line([start, end], fill=color, width=width)

    x1, y1 = start
    x2, y2 = end

    # 下向き
    if y2 > y1:
        draw.line(
            [(x2, y2), (x2-8, y2-12)],
            fill=color, width=width
        )
        draw.line(
            [(x2, y2), (x2+8, y2-12)],
            fill=color, width=width
        )

    # 上向き
    elif y2 < y1:
        draw.line(
            [(x2, y2), (x2-8, y2+12)],
            fill=color, width=width
        )
        draw.line(
            [(x2, y2), (x2+8, y2+12)],
            fill=color, width=width
        )


# =========================
# セルの中心座標
# index=0 が一番下
# =========================
def get_cell_center(index):
    x = STACK_CENTER_X

    y = (
        STACK_Y
        + (STACK_CAPACITY - index - 1) * CELL_H
        + CELL_H / 2
    )

    return x, y


# =========================
# スタック本体の描画
# =========================
def draw_stack(draw, stack_data, hide_top=False):

    # タイトル
    draw_center_text(
        draw,
        WIDTH / 2,
        35,
        "Stack (LIFO)",
        font_title,
        TITLE_COLOR
    )

    # 3段の箱を描画
    for i in range(STACK_CAPACITY):

        x1 = STACK_X
        y1 = STACK_Y + i * CELL_H
        x2 = x1 + CELL_W
        y2 = y1 + CELL_H

        draw.rectangle(
            (x1, y1, x2, y2),
            outline=BOX_OUTLINE,
            width=2
        )

    # スタック内のデータを描画
    for i, value in enumerate(stack_data):

        # pop中は一番上の値を非表示
        if hide_top and i == len(stack_data) - 1:
            continue

        x, y = get_cell_center(i)

        draw_center_text(
            draw,
            x, y,
            value,
            font_value,
            TEXT_COLOR
        )

    # push用の下向き矢印
    draw_arrow(
        draw,
        (STACK_X + CELL_W + 35, 65),
        (STACK_X + CELL_W + 35, 110),
        ARROW_COLOR
    )

    # pop用の上向き矢印
    draw_arrow(
        draw,
        (STACK_X - 35, 110),
        (STACK_X - 35, 65),
        ARROW_COLOR
    )

    draw_center_text(
        draw,
        STACK_X + CELL_W + 65,
        125,
        "push",
        font_text,
        INPUT_COLOR
    )

    draw_center_text(
        draw,
        STACK_X - 65,
        125,
        "pop",
        font_text,
        OUTPUT_COLOR
    )


# =========================
# 1フレーム生成
# =========================
def make_frame(
    stack_data,
    operation="",
    input_value=None,
    output_value=None,
    moving_marker=None,
    hide_top=False
):

    img = Image.new(
        "RGB",
        (WIDTH, HEIGHT),
        BG_COLOR
    )

    draw = ImageDraw.Draw(img)

    draw_stack(draw, stack_data, hide_top)

    # 固定ラベル
    draw_center_text(
        draw, INPUT_X, 40,
        "Input", font_text, INPUT_COLOR
    )

    draw_center_text(
        draw, OUTPUT_X, 40,
        "Output", font_text, OUTPUT_COLOR
    )

    # 入力マーカー
    if input_value is not None:
        draw_marker(
            draw,
            INPUT_X, MARKER_Y,
            input_value, INPUT_COLOR
        )

    # 出力マーカー
    if output_value is not None:
        draw_marker(
            draw,
            OUTPUT_X, MARKER_Y,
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

    # 操作表示
    draw_center_text(
        draw,
        WIDTH / 2,
        310,
        f"Operation: {operation}",
        font_text,
        TEXT_COLOR
    )

    return img


# =========================
# 滑らかな移動
# =========================
def interpolate_positions(start, end, steps):

    x1, y1 = start
    x2, y2 = end

    for i in range(steps):

        t = i / (steps - 1)

        # イージング
        t = t * t * (3 - 2 * t)

        x = x1 + (x2-x1) * t
        y = y1 + (y2-y1) * t

        yield x, y


# =========================
# フレーム管理
# =========================
frames = []
durations = []
stack = []


def add_frame(img, duration=100):
    frames.append(img)
    durations.append(duration)


# =========================
# 移動アニメーション
# =========================
def animate_marker(start, end, value, color,
                   operation, hide_top=False):

    for x, y in interpolate_positions(start, end, 12):
        add_frame(
            make_frame(
                stack,
                operation=operation,
                moving_marker={
                    "value": value,
                    "x": x,
                    "y": y,
                    "color": color
                },
                hide_top=hide_top
            ),
            duration=55
        )


# =========================
# 0. 空のスタック
# =========================
add_frame(
    make_frame(stack, operation="Start"),
    duration=1000
)


# =========================
# 1～3. push(A, B, C)
# =========================
for value in ["A", "B", "C"]:

    operation = f"push({value})"

    # 入力値を表示
    add_frame(
        make_frame(
            stack,
            operation=operation,
            input_value=value
        ),
        duration=500
    )

    # 入力エリアからスタック上部へ
    animate_marker(
        (INPUT_X, MARKER_Y),
        (ENTRY_X, ENTRY_Y),
        value,
        INPUT_COLOR,
        operation
    )

    # 上から空きセルへ落とす
    target = get_cell_center(len(stack))

    animate_marker(
        (ENTRY_X, ENTRY_Y),
        target,
        value,
        INPUT_COLOR,
        operation
    )

    # 実際にスタックに追加
    stack.append(value)

    add_frame(
        make_frame(stack, operation=operation),
        duration=700
    )


# =========================
# 4. pop() でCを取り出す
# =========================
operation = "pop()"

# 一番上のデータ
output = stack[-1]

add_frame(
    make_frame(stack, operation=operation),
    duration=600
)

# Cをスタック上部へ引き上げる
source = get_cell_center(len(stack) - 1)

animate_marker(
    source,
    (ENTRY_X, ENTRY_Y),
    output,
    OUTPUT_COLOR,
    operation,
    hide_top=True
)

# 左側の出力エリアへ
animate_marker(
    (ENTRY_X, ENTRY_Y),
    (OUTPUT_X, MARKER_Y),
    output,
    OUTPUT_COLOR,
    operation,
    hide_top=True
)

# 実際にpop
removed_value = stack.pop()

# AとBが残り、Cが出力される
add_frame(
    make_frame(
        stack,
        operation=operation,
        output_value=removed_value
    ),
    duration=1800
)


# =========================
# GIF保存
# =========================
frames[0].save(
    "stack_lifo.gif",
    save_all=True,
    append_images=frames[1:],
    duration=durations,
    loop=0,
    optimize=False
)

print("stack_lifo.gif を保存しました。")
