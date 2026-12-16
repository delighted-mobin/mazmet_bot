from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display
import jdatetime
from datetime import timedelta
import datetime
import os
import httpx
import main as main

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FONT_PATH = os.path.join(BASE_DIR, "fonts", "Vazirmatn-RD-Bold.ttf")

BLUE = "#0876B9"
DARK_BLUE = "#123653"
GRID_COLOR = "#B7C9DA"
WHITE = "#FFFFFF"

def fa(text):
    """آماده‌سازی متن فارسی برای Pillow"""

    return get_display(
        arabic_reshaper.reshape(str(text))
    )


def fa_num(value):
    """تبدیل اعداد انگلیسی به فارسی"""

    return str(value).translate(
        str.maketrans(
            "0123456789",
            "۰۱۲۳۴۵۶۷۸۹"
        )
    )

def load_font(size):
    return ImageFont.truetype(FONT_PATH, size)

def draw_centered_text(draw, position, text, font, fill, anchor):
    """نوشتن متن با مرکزیت مشخص"""

    draw.text(
        position,
        text,
        font=font,
        fill=fill,
        anchor=anchor
    )

title_font = load_font(25)
small_font = load_font(21)
value_font = load_font(24)

stations = [
    {"name": "ساری", "id": 40759},
    {"name": "دشت ناز", "id": 40788},
    {"name": "قراخیل", "id": 40737},
    {"name": "آمل", "id": 99309},
    {"name": "بابلسر", "id": 40736},
    {"name": "ایزدشهر", "id": 99308},
    {"name": "بندرامیراباد", "id": 99306},
    {"name": "جویبار", "id": 18377},
    {"name": "تنکابن", "id": 18332},
    {"name": "گلوگاه", "id": 99299},
    {"name": "رامسر", "id": 40732},
    {"name": "نوشهر", "id": 40734},
    {"name": "شیاده", "id": 18488},
    {"name": "پل سفید", "id": 99360},
    {"name": "آلاشت", "id": 99361},
    {"name": "کجور", "id": 99348},
    {"name": "کلاردشت", "id": 18410},
    {"name": "سیاه بیشه", "id": 40735},
    {"name": "بلده", "id": 99357},
    {"name": "بیشه بنه", "id": 18389},
    {"name": "دلیر", "id": 18423},
    {"name": "رینه", "id": 99340},
    {"name": "امام زاده عبدلله", "id": 18468},
    {"name": "لائی", "id": 18426},
]


async def get_station_by_id(station_id):

    for x,i in enumerate(main.caching):
        if i["key"] == f"do_station_id_{station_id}":
            d,_d = datetime.datetime.now(), main.caching[x]["last_use"]
            diff = d - _d
            
            if diff.total_seconds() > 200:
                break
            else:
                return main.caching[x]["item"]

    client = httpx.AsyncClient(
        timeout=10,
        limits=httpx.Limits(
            max_connections=30,
            max_keepalive_connections=20
        )
    )

    resp = await client.get(f"https://webapp.irimo.ir/metapi/weatherapi.php?code={station_id}")
    resp.raise_for_status()
    _data = resp.json()
    data = []

    data.append({
            "name": _data.get("persian_title","نامشخص"),
            "temp": _data.get("temprature_c", 0),
            "rain24": _data.get("rain", 0),
            "humidity": _data.get("humidity", 0),
            "up_time": datetime.datetime.strptime(str(_data.get("update_time", "2026-0-0 00:00")).replace("T"," ").replace("+03:30", ""), "%Y-%m-%d %H:%M:%S") + timedelta(hours=3,minutes=30),
            "desc": _data.get("weather_desc_farsi","نامشخص") if _data.get("weather_desc_farsi", "نامشخص") != "-نامشخص-" else "صاف",
            "wind_speed": _data.get("wind_speed_ms", 0),
            "wind_direction": _data.get("wind_direction_id", 0),
            "visibility": _data.get("visibility", 0),
            "feel_temp": _data.get("sensation_temperature", 0),
            "max_temp": _data.get("max_temprature", 0),
            "min_temp": _data.get("min_temprature", 0)
        })

    main.caching.append({"key": f"do_station_id_{station_id}", "item": data[0], "last_use": datetime.datetime.now()})
    return data[0]

async def do_station(station_id):
    for x,i in enumerate(main.caching):
        if i["key"] == f"do_station_{station_id}":
            d,_d = datetime.datetime.now(), main.caching[x]["last_use"]
            diff = d - _d
            
            if diff.total_seconds() > 200:
                break
            else:
                return main.caching[x]["item"]

    client = httpx.AsyncClient(
            timeout=10,
            limits=httpx.Limits(
                max_connections=30,
                max_keepalive_connections=20
        )
    )

    resp = await client.get(f"https://webapp.irimo.ir/metapi/weatherapi.php?code={station_id}")
    resp.raise_for_status()
    _data = resp.json()

    months = [
        "فروردین", "اردیبهشت", "خرداد",
        "تیر", "مرداد", "شهریور",
        "مهر", "آبان", "آذر",
        "دی", "بهمن", "اسفند"
    ]
    colours = {
        "night_main": "#E8E8E8",
        "day_main": "#0D2A44",
        "night_main2": "#89C8FF",
        "day_main2": "#E8E8E8"
    }

    now = jdatetime.datetime.now() + timedelta(hours=3, minutes=30)
    month = months[now.month-1]
    time = now.strftime("%H:%M")

    data = []

    data.append({
        "name": _data.get("persian_title","نامشخص"),
        "temp": _data.get("temprature_c", 0),
        "rain24": _data.get("rain", 0),
        "humidity": _data.get("humidity", 0),
        "up_time": datetime.datetime.strptime(str(_data.get("update_time", "2026-0-0 00:00")).replace("T"," ").replace("+03:30", ""), "%Y-%m-%d %H:%M:%S") + timedelta(hours=3,minutes=30),
        "desc": _data.get("weather_desc_farsi","نامشخص") if _data.get("weather_desc_farsi", "نامشخص") != "-نامشخص-" else "صاف",
        "wind_speed": _data.get("wind_speed_ms", 0),
        "wind_direction": _data.get("wind_direction_id", 0),
        "visibility": _data.get("visibility", 0),
        "feel_temp": _data.get("sensation_temperature", 0),
        "max_temp": _data.get("max_temprature", 0),
        "min_temp": _data.get("min_temprature", 0)
    })
    data = data[0]

    if data["name"] == "ساری-فرودگاه دشت ناز":
        data["name"] = "دشت ناز"

    wind = "شمالی" if data["wind_direction"] < 15 or data["wind_direction"] >= 345 else "شمال شرقی" if  data["wind_direction"] >= 15 and data["wind_direction"] < 75 else "شرقی" if data["wind_direction"] >= 75 and data["wind_direction"] < 105 else "جنوب شرقی " if data["wind_direction"] >= 105 and data["wind_direction"] < 165 else "جنوبی" if data["wind_direction"] >= 165 and data["wind_direction"] < 195 else "جنوب غربی" if data["wind_direction"] >= 195 and data["wind_direction"] < 255 else "غربی" if data["wind_direction"] >= 255 and data["wind_direction"] < 285 else "شمال غربی" if data["wind_direction"] >= 285 and data["wind_direction"] < 345 else "آرام"
    wind_s = str(data["wind_speed"]).replace("m","")
    wind_caption = fa(f" متر بر ثانیه - {wind} ")+fa_num(wind_s) if wind_s != "0" else fa("بدون وزش محسوس - آرام")
    wind_km_caption = fa(f" {fa_num(int(wind_s)*3.6)} کیلومتر بر ساعت") if int(wind_s) != 0 else ""
    status = "clear"
    u_time = data["up_time"].strftime("%H:%M")

    for i in ["صاف","پاک","آفتاب","آفتابی"]:
        if i in data["desc"]:
            status = "clear"

    for i in ["نیمه ابری","نیمه","کمی","مقداری","-نامشخص-","نامشخص","وزش","باد"]:
        if i in data["desc"]:
            status = "cloudyp"

    for i in ["ابری","مه","رقیق","غلیظ","دمه"]:
        if i in data["desc"]:
            status = "cloudy"

    for i in ["باران","شدید","خفیف","سنگین","نرم","ریزه","بارندگی"]:
        if i in data["desc"]:
            status = "rainy"

    path = ""
    t = "day"

    if now.hour >= 6 and now.hour < 18:
        path,t = "day","day"
    else:
        path,t = "night","night"


    TEMPLATE_PATH = os.path.join(BASE_DIR,"templates",f"{path}_{status}.png")
    img = Image.open(TEMPLATE_PATH).convert("RGBA")
    draw = ImageDraw.Draw(img)


    dt = [
        {"position": (1029, 126), "text": fa(data["name"]), "font": load_font(26), "fill": "#0D2A44", "anchor": "mm"},
        {"position": (824, 126), "text": fa("مازندران"), "font": load_font(27), "fill": "#0D2A44", "anchor": "mm"},
        {"position": (280, 126), "text": fa(month)+fa_num(f"  {now.day}  -  {time}"), "font": load_font(26), "fill": "#0D2A44", "anchor": "mm"},
        {"position": (1110, 235), "text": fa("هوای حاضر"), "font": load_font(34), "fill":colours[t+"_main2"], "anchor": "rm"},
        {"position": (935, 235), "text": fa(data["desc"]), "font": load_font(37), "fill": colours[t+"_main"], "anchor": "rm"},
        {"position": (957, 335), "text": fa_num(data["temp"])+"°", "font": load_font(87), "fill": colours[t+"_main"], "anchor": "mm"},
        {"position": (1087, 455), "text": fa("بیشینه "), "font": load_font(28), "fill": "#F92825", "anchor": "rm"},
        {"position": (854, 455), "text": fa("کمینه "), "font": load_font(28), "fill": "#245DA1", "anchor": "rm"},
        {"position": (732, 456), "text": fa_num(data["min_temp"])+"°", "font": load_font(27), "fill": "#245DA1", "anchor": "mm"},
        {"position": (974, 456), "text": fa_num(data["max_temp"])+"°", "font": load_font(27), "fill": "#F92825", "anchor": "mm"},
        {"position": (872, 656), "text": fa(" درصد ")+fa_num(data["humidity"]), "font": load_font(40), "fill": "#203B69", "anchor": "mm"},
        {"position": (344, 656), "text": fa(" میلی متر ")+fa_num(data["rain24"]), "font": load_font(40), "fill": "#203B69", "anchor": "mm"},
        {"position": (873, 873), "text": fa_num(data["feel_temp"])+"°", "font": load_font(44), "fill": "#203B69", "anchor": "mm"},
        {"position": (344, 873), "text": fa(" متر ")+fa_num(f"{data["visibility"]:,}",) if data["visibility"] != 0 else fa("گزارش نشده"), "font": load_font(40), "fill": "#203B69", "anchor": "mm"},
        {"position": (633, 1046), "text": wind_caption, "font": load_font(32), "fill": "#203B69", "anchor": "mm"},
        {"position": (633, 1090), "text": wind_km_caption, "font": load_font(32), "fill": "#203B69", "anchor": "mm"},
        {"position": (623, 1206), "text": fa_num(f"{u_time}")+fa(" آخرین آپدیت ایستگاه: "), "font": load_font(32), "fill": "#F0E9D4", "anchor": "mm"},
    ]

    for i in dt:
        draw_centered_text(
            draw=draw,
            position=i["position"],
            text=i["text"],
            font=i["font"],
            fill=i["fill"],
            anchor=i["anchor"]
        )

    WIND_METER = os.path.join(BASE_DIR, "templates", "wind_meter.png")
    im = Image.open(WIND_METER).convert("RGBA")
    am = im.rotate(-data["wind_direction"])
    img.alpha_composite(am, (244,960))

    main.caching.append({"key": f"do_station_{station_id}", "item": img, "last_use": datetime.datetime.now()})
    return img
