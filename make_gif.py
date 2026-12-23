# make_gif.py
# GIF-анимация: курсор нажимает на вкладки меню
from PIL import Image, ImageDraw, ImageFont

W, H = 600, 400
WHITE = (255, 255, 255)
DARK = (34, 34, 34)
GRAY = (102, 102, 102)
BLUE = (45, 108, 223)
BLUE_HOVER = (30, 87, 189)
BG = (245, 245, 245)
BORDER = (221, 221, 221)

try:
    font_bold = ImageFont.truetype("arialbd.ttf", 20)
    font_small = ImageFont.truetype("arial.ttf", 14)
    font_title = ImageFont.truetype("arialbd.ttf", 18)
    font_label = ImageFont.truetype("arial.ttf", 13)
except Exception:
    font_bold = font_small = font_title = font_label = ImageFont.load_default()


def cursor(d, x, y):
    d.polygon([(x, y), (x, y + 20), (x + 6, y + 14),
               (x + 10, y + 22), (x + 14, y + 20),
               (x + 10, y + 12), (x + 18, y + 12)],
              fill=DARK)


def draw_header(d, active=None):
    d.rectangle((0, 0, W, 50), fill=BG)
    d.line((0, 50, W, 50), fill=BORDER, width=1)
    tabs = ["Услуги", "Портфолио", "О студии", "Отзывы", "Контакты"]
    x = 60
    for t in tabs:
        color = BLUE if t == active else DARK
        d.text((x, 25), t, fill=color, font=font_small, anchor="mm")
        x += 78
    d.rounded_rectangle((500, 12, 585, 38), radius=5, fill=BLUE)
    d.text((542, 25), "Записаться", fill=WHITE, font=font_label, anchor="mm")


frames = []

# Кадр 1 — главная, курсор над меню
img = Image.new("RGB", (W, H), WHITE)
d = ImageDraw.Draw(img)
draw_header(d)
d.text((W // 2, 130), "Разрабатываем сайты для бизнеса",
       fill=DARK, font=font_bold, anchor="mm")
cursor(d, 80, 60)
frames.append(img)

# Кадр 2 — курсор наводится на «Услуги»
img = Image.new("RGB", (W, H), WHITE)
d = ImageDraw.Draw(img)
draw_header(d, active="Услуги")
d.text((W // 2, 130), "Услуги", fill=DARK, font=font_bold, anchor="mm")
d.rounded_rectangle((80, 180, 240, 300), radius=8, outline=BORDER, width=2, fill=WHITE)
d.text((160, 220), "Лендинги", fill=DARK, font=font_small, anchor="mm")
d.text((160, 250), "от 30 000 руб.", fill=GRAY, font=font_small, anchor="mm")
d.rounded_rectangle((260, 180, 420, 300), radius=8, outline=BORDER, width=2, fill=WHITE)
d.text((340, 220), "Корп. сайты", fill=DARK, font=font_small, anchor="mm")
d.text((340, 250), "от 80 000 руб.", fill=GRAY, font=font_small, anchor="mm")
cursor(d, 80, 40)
frames.append(img)

# Кадр 3 — курсор на «Портфолио»
img = Image.new("RGB", (W, H), WHITE)
d = ImageDraw.Draw(img)
draw_header(d, active="Портфолио")
d.text((W // 2, 130), "Портфолио", fill=DARK, font=font_bold, anchor="mm")
d.rounded_rectangle((80, 170, 520, 330), radius=8, outline=BORDER, width=2, fill=WHITE)
d.text((300, 210), "Лендинг для кофейни", fill=DARK, font=font_small, anchor="mm")
d.text((300, 240), "Задача - принимать онлайн-заказы", fill=GRAY, font=font_small, anchor="mm")
d.text((300, 270), "Результат - +30% заказов", fill=GRAY, font=font_small, anchor="mm")
cursor(d, 160, 40)
frames.append(img)

# Кадр 4 — курсор на «О студии»
img = Image.new("RGB", (W, H), WHITE)
d = ImageDraw.Draw(img)
draw_header(d, active="О студии")
d.text((W // 2, 130), "О студии", fill=DARK, font=font_bold, anchor="mm")
d.text((300, 190), "Команда", fill=DARK, font=font_small, anchor="mm")
d.text((300, 230), "Марк - разработчик", fill=GRAY, font=font_small, anchor="mm")
d.text((300, 260), "Анна - дизайнер", fill=GRAY, font=font_small, anchor="mm")
d.text((300, 290), "Игорь - менеджер проектов", fill=GRAY, font=font_small, anchor="mm")
cursor(d, 250, 40)
frames.append(img)

# Кадр 5 — курсор на «Записаться»
img = Image.new("RGB", (W, H), WHITE)
d = ImageDraw.Draw(img)
draw_header(d)
d.rounded_rectangle((500, 12, 585, 38), radius=5, fill=BLUE_HOVER)
d.text((542, 25), "Записаться", fill=WHITE, font=font_label, anchor="mm")
d.text((W // 2, 130), "Записаться на консультацию", fill=DARK, font=font_bold, anchor="mm")
d.rounded_rectangle((120, 170, 480, 340), radius=8, fill=BG, outline=BORDER, width=2)
d.text((300, 200), "Заявка", fill=DARK, font=font_title, anchor="mm")
d.rounded_rectangle((150, 220, 450, 250), radius=4, fill=WHITE, outline=BORDER)
d.text((162, 235), "Имя", fill=GRAY, font=font_label, anchor="lm")
d.rounded_rectangle((150, 260, 450, 290), radius=4, fill=WHITE, outline=BORDER)
d.text((162, 275), "Телефон", fill=GRAY, font=font_label, anchor="lm")
cursor(d, 520, 50)
frames.append(img)

frames[0].save(
    "static/images/animation.gif",
    save_all=True,
    append_images=frames[1:],
    duration=900,
    loop=0,
    optimize=True,
)
print("animation.gif готов")