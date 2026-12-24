# python-gif-animation
PythonとPillowを使用して、キュー（Queue）とスタック（Stack）の動きをGIFアニメーションで可視化したプログラムです。

生成AI（ChatGPT）を活用し、仕様の検討や動作確認、修正を繰り返しながら作成しました。

## Queue（FIFO）
先入れ先出し（First In, First Out）の動作を表しています。

A → B → C の順番にデータを追加し、最初に追加したAを取り出します。

![Queue Animation](queue_fifo.gif)

## Stack（LIFO）
後入れ先出し（Last In, First Out）の動作を表しています。

A → B → C の順番にデータを追加し、最後に追加したCを取り出します。

![Stack Animation](stack_lifo.gif)

## 使用技術
- Python
- Pillow

## 実行方法
### 1. ライブラリのインストール

```bash
python -m pip install Pillow
```

### 2. キューのGIFを生成

```bash
python queue_fifo.py
```

### 3. スタックのGIFを生成

```bash
python stack_lifo.py
```


それぞれ `queue_fifo.gif`、`stack_lifo.gif` が生成されます。
