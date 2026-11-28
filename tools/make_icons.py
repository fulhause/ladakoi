#!/usr/bin/env python3
"""ホーム画面のアイコンを作る（④ロゴ案：上にロゴ、下からリレがのぞく）。

使い方:  python3 tools/make_icons.py

game/assets/ の立ち絵とロゴから、次の4つを作り直す。
- icon-180.png          iPhone・iPad のホーム画面用（apple-touch-icon）
- icon-192.png / 512    Android・PC 用
- icon-maskable-512.png Android が丸や角丸に切り抜く用（大事なものを中央80%に収める）
アイコンを作り直したら、game/index.html の VERSION を上げて tools/split_assets.py を流す。
"""
import glob
import os

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, 'game', 'assets')
N = 512


def load(pat):
    return Image.open(glob.glob(os.path.join(A, pat))[0]).convert('RGBA')


def background():
    im = Image.new('RGBA', (N, N))
    d = ImageDraw.Draw(im)
    top, bottom = (255, 236, 242), (255, 196, 218)
    for y in range(N):
        t = y / (N - 1)
        d.line([(0, y), (N, y)], fill=tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3)) + (255,))
    for yy in range(-40, N + 60, 56):  # 水玉
        for xx in range(-40, N + 60, 56):
            o = 28 if (yy // 56) % 2 else 0
            d.ellipse((xx + o - 7, yy - 7, xx + o + 7, yy + 7), fill=(255, 255, 255, 170))
    return im


def with_shadow(bg, im, xy):
    a = im.split()[3].point(lambda v: v * 90 // 255)
    sh = Image.new('RGBA', im.size, (150, 40, 90, 0))
    sh.putalpha(a)
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), (xy[0], xy[1] + 8))
    bg.alpha_composite(im, xy)


def make(logo_w, logo_y, face, face_y):
    bg = background()
    rire = load('imgdata-rire-h.*.webp').crop((80, 0, 560, 480)).resize((face, face), Image.LANCZOS)
    with_shadow(bg, rire, ((N - face) // 2, face_y))
    logo = load('logo.*.webp')
    logo = logo.resize((logo_w, int(logo.height * logo_w / logo.width)), Image.LANCZOS)
    with_shadow(bg, logo, ((N - logo_w) // 2, logo_y))
    return bg.convert('RGB')


def main():
    icon = make(logo_w=470, logo_y=40, face=360, face_y=N - 360 + 55)
    icon.save(os.path.join(A, 'icon-512.png'), optimize=True)
    icon.resize((192, 192), Image.LANCZOS).save(os.path.join(A, 'icon-192.png'), optimize=True)
    icon.resize((180, 180), Image.LANCZOS).save(os.path.join(A, 'icon-180.png'), optimize=True)
    # 切り抜かれても欠けないように、ロゴと顔を中央の円（直径80%）に収める
    mask = make(logo_w=330, logo_y=118, face=290, face_y=N - 290 + 20)
    mask.save(os.path.join(A, 'icon-maskable-512.png'), optimize=True)
    print('アイコンを作り直しました')


if __name__ == '__main__':
    main()
