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
    {"name": "کیاسر", "id": 40760}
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

async def do_nowweather():

    BACKGROUND = os.path.join(BASE_DIR, "templates", "mazandaran_map.png")
    NONE = os.path.join(BASE_DIR, "templates","icon", "none.png")
    POINTER = os.path.join(BASE_DIR,"templates","icon", "pointer.png")

    backgroud = Image.open(BACKGROUND)
    draw = ImageDraw.Draw(backgroud)
    j_now = jdatetime.datetime.now()

    ex = Image.open(NONE).resize((70,58))
    _pointer = Image.open(POINTER)

    overlay = ex.resize((70,58))
    centre_x = ex.width // 2
    centre_y = ex.height // 2

    centre2_x = _pointer.width // 2
    centre2_y = _pointer.height // 2
    
    data = []

    client = httpx.AsyncClient(
            timeout=10,
            limits=httpx.Limits(
                max_connections=30,
                max_keepalive_connections=20
        )
    )

    resp = await client.get(f"https://webapp.irimo.ir/metapi/public.json")
    _data = resp.json()

    positions = [
        {
            #رامسر
            "wmo_code": 40732,
            "x1": 128, "y1": 330,
            "x2": 200, "y2": 329,
            "x3": 128, "y3": 380,
            "x4": 202, "y4": 380,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #تنکابن
            "wmo_code": 18332,
            "x1": 364, "y1": 253,
            "x2": 436, "y2": 250,
            "x3": 369, "y3": 301,
            "x4": 438, "y4": 300,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #کلاردشت
            "wmo_code": 18410,
            "x1": 316, "y1": 545,
            "x2": 388, "y2": 547,
            "x3": 314, "y3": 590,
            "x4": 390, "y4": 592,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #دلیر
            "wmo_code": 18423,
            "x1": 349, "y1": 811,
            "x2": 420, "y2": 810,
            "x3": 347, "y3": 856,
            "x4": 422, "y4": 860,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #سیاه بیشه
            "wmo_code": 40735,
            "x1": 536, "y1": 895,
            "x2": 619, "y2": 900,
            "x3": 536, "y3": 944,
            "x4": 621, "y4": 943,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #کجور
            "wmo_code": 99348,
            "x1": 667, "y1": 672,
            "x2": 739, "y2": 674,
            "x3": 670, "y3": 723,
            "x4": 740, "y4": 722,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #امام زاده عبدلله
            "wmo_code": 18468,
            "x1": 936, "y1": 648,
            "x2": 1051, "y2": 648,
            "x3": 936, "y3": 696,
            "x4": 1050, "y4": 699,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #بلده
            "wmo_code": 99357,
            "x1": 907, "y1": 821,
            "x2": 980, "y2": 821,
            "x3": 908, "y3": 875,
            "x4": 981, "y4": 876,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #رینه
            "wmo_code": 99340,
            "x1": 995, "y1": 988,
            "x2": 1066, "y2": 989,
            "x3": 997, "y3": 1042,
            "x4": 1068, "y4": 1040,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #نوشهر
            "wmo_code": 40734,
            "x1": 685, "y1": 355,
            "x2": 757, "y2": 357,
            "x3": 685, "y3": 409,
            "x4": 759, "y4": 409,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #ایزدشهر
            "wmo_code": 99308,
            "x1": 948, "y1": 382,
            "x2": 1024, "y2": 385,
            "x3": 950, "y3": 433,
            "x4": 1023, "y4": 435,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #آمل
            "wmo_code": 99309,
            "x1": 1182, "y1": 492,
            "x2": 1253, "y2": 493,
            "x3": 1184, "y3": 541,
            "x4": 1252, "y4": 542,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #شیاده
            "wmo_code": 18488,
            "x1": 1223, "y1": 763,
            "x2": 1295, "y2": 762,
            "x3": 1223, "y3": 816,
            "x4": 1292, "y4": 817,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #بابلسر
            "wmo_code": 40736,
            "x1": 1230, "y1": 303,
            "x2": 1302, "y2": 305,
            "x3": 1233, "y3": 357,
            "x4": 1300, "y4": 357,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #جویبار
            "wmo_code": 18377,
            "x1": 1431, "y1": 281,
            "x2": 1502, "y2": 282,
            "x3": 1432, "y3": 331,
            "x4": 1500, "y4": 332,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #دشت ناز
            "wmo_code": 40788,
            "x1": 1609, "y1": 374,
            "x2": 1686, "y2": 377,
            "x3": 1610, "y3": 424,
            "x4": 1682, "y4": 424,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #بندر امیراآباد
            "wmo_code": 99306,
            "x1": 1682, "y1": 182,
            "x2": 1783, "y2": 184,
            "x3": 1683, "y3": 230,
            "x4": 1780, "y4": 232,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #ساری
            "wmo_code": 40759,
            "x1": 1593, "y1": 602,
            "x2": 1669, "y2": 604,
            "x3": 1592, "y3": 659,
            "x4": 1667, "y4": 659,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #قراخیل
            "wmo_code": 40737,
            "x1": 1401, "y1": 697,
            "x2": 1473, "y2": 697,
            "x3": 1400, "y3": 751,
            "x4": 1470, "y4": 752,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #آلاشت
            "wmo_code": 99361,
            "x1": 1326, "y1": 983,
            "x2": 1402, "y2": 984,
            "x3": 1327, "y3": 1037,
            "x4": 1400, "y4": 1038,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #پل سفید
            "wmo_code": 99360,
            "x1": 1587, "y1": 955,
            "x2": 1669, "y2": 956,
            "x3": 1586, "y3": 1012,
            "x4": 1667, "y4": 1013,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #کیاسر
            "wmo_code": 40760,
            "x1": 1876, "y1": 831,
            "x2": 1954, "y2": 833,
            "x3": 1876, "y3": 888,
            "x4": 1952, "y4": 889,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #لائی
            "wmo_code": 18426,
            "x1": 1861, "y1": 635,
            "x2": 1935, "y2": 637,
            "x3": 1861, "y3": 691,
            "x4": 1934, "y4": 693,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #بیشه بنه
            "wmo_code": 18389,
            "x1": 2060, "y1": 610,
            "x2": 2135, "y2": 611,
            "x3": 2060, "y3": 666,
            "x4": 2133, "y4": 668,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
        {
            #گلوگاه
            "wmo_code": 99299,
            "x1": 2066, "y1": 412,
            "x2": 2141, "y2": 413,
            "x3": 2067, "y3": 468,
            "x4": 2143, "y4": 471,
            "h": 0, "wd": 0, "t": 0,
            "d": 0
        },
    ]

    u_time = None
    for x,i in enumerate(_data):
        if i["province_id"] == 2 and i["rrr24"] != None:
            for w,y in enumerate(positions):
                if i["local_station"] == "بابلسر":
                    u_time = datetime.datetime.strptime(i["data_time_text"], "%Y-%m-%d %H:%M:%S") + timedelta(hours=3,minutes=30)
                if y["wmo_code"] == int(i["wmo_code"]):

                    positions[w]["t"] = float(i["t"] if i["t"] != None else 0.0)
                    positions[w]["h"] = int(float(i["u"] if i["u"] != None else 0))
                    positions[w]["wd"] = int(float(i["dd"] if i["dd"] != None else 0.0))
                    positions[w]["d"] = int(i["weather"] if i["weather"] != None else 0)

    _d = []
    for i in positions:
        _d.append(i["t"])
        
    _max = max(_d)
    _min = min(_d)
    _v = int(abs((int(_max) - int(_min)))/5)
    print(_max)
    print(_min)
    print(_v)

    def get_color(value, m, mn, _v):
        stops = [
            ((int(mn)), (0, 0, 255)),
            ((int(m)-(_v+_v+_v)), (0, 180, 255)),
            ((int(m)-(_v+_v)), (0, 200, 80))
            ((int(m)-(_v)), (255, 220, 0)),
            ((int(m)), (255, 0, 0))
        ]

        value = max((int(mn)), min(int(m), value))

        for i in range(len(stops) - 1):
            v1, c1 = stops[i]
            v2, c2 = stops[i + 1]

            if v1 <= value <= v2:
                ratio = (value - v1) / (v2 - v1)

                return tuple(
                    int(a + (b - a) * ratio)
                    for a, b in zip(c1, c2)
                )

        return stops[-1][1]


    for i in positions:
        path = ""
        match i["d"]:
            case 1:
                path = "clear"
            case 2:
                " کمی ابری "
                path = "pcloud"
            case 3:
                "قسمتی ابری "
                path = "cloud"
            case 4:
                " نیمه ابری  "
                path = "cloud"
            case 5:
                " ابری "
                path = "full_cloud"
            case 6:
                " بتدریج ابری "
                path = "pcloud"
            case 7:
                " رشد ابر درارتفاعات "
                path = "full_cloud"
            case 8:
                " کاهش ابر "
                path = "pcloud"
            case 9:
                " افزایش ابر "
                path = "full_cloud"
            case 10:
                " کاهش دما "
                path = "cold"
            case 11:
                " افزایش دما "
                path = "hot"
            case 12:
                " کاهش باد "
                path = "wind"
            case 13:
                " افزایش باد "
                path = "wind"
            case 14:
                " رعد وبرق "
                path = "lighting"
            case 15:
                " رگبار با رعد وبرق "
                path = "storm"
            case 16:
                " رعد وبرق با بارش "
                path = "storm"
            case 17:
                " وزش باد "
                path = "wind"
            case 18:
                " باد وگرد وخاک "
                path = "wind"
            case 19:
                " وزش باد شدید "
                path = "wind"
            case 20:
                " غبار آلود "
                path = "fog"
            case 21:
                " غبار محلی "
                path = "fog"
            case 22:
                " غبار صبحگاهی "
                path = "fog"
            case 23:
                " مه آلود "
                path = "fog"
            case 24:
                " مه رقیق "
                path = "fog"
            case 25:
                " مه غلیظ "
                path = "fog"
            case 26:
                " بارش پراکنده "
                path = "rain"
            case 27:
                " بارش پراکنده "
                path = "rain"
            case 28:
                " ابري با احتمال بارش "
                path = "full_cloud"
            case 29:
                " بارش خفیف باران "
                path = "rain"
            case 30:
                " رگبار باران "
                path = "heavy_rain"
            case 31:
                " بارش باران   "
                path = "rain"
            case 32:
                " بارش باران وبرف "
                path = "snow_rain"
            case 33:
                " رگبار برف "
                path = "snow"
            case 34:
                " بارش برف "
                path = "snow"
            case 35:
                " تگرگ "
                path = "hail"
            case 36:
                " کولاک برف "
                path = "snow"
            case 37:
                " توفان وگردوخاک "
                path = "wind"
            case 38:
                " دربا ارام "
                path = "sun"
            case 39:
                " دریا مواج"
                path = "pcloud"
            case 40:
                " هوا آلوده "
                path = "full_cloud"
            case 41:
                " افزایش رطوبت و شرجی "
                path = "hot"
            case 42:
                " گردوخاک "
                path = "wind"
            case 43:
                " باران ریزه "
                path = "rain"
            case 44:
                " باران یخزن "
                path = "snow_rain"
            case 45:
                " بارش پراکنده باران "
                path = "rain"
            case 46:
                " بارش پراکنده برف "
                path = "snow"
            case 47:
                " بتدریج کاهش ابر "
                path = "cloud"
            case 48:
                " بدون بارش "
                path = "pcloud"
            case 49:
                " دود آلود "
                path = "pcloud"
            case 50:
                " غبار آلود همراه با وزش باد "
                path = "wind"
            case 51:
                " کاهش زیاد دما "
                path = "cold"
            case 52:
                " افزایش زیاد دما "
                path = "hot"
            case 53:
                " هوا ناسالم "
                path = "pcloud"
            case 54:
                " هوا ناسالم برای گروه های حساس "
                path = "pcloud"
            case 55:
                " یخبندان "
                path = "icing"
            case _:
                path = "none"
            

        if path == "cloud":
            if j_now.hour > 6 and j_now.hour < 17:
                path = "day_cloud"
            else: path = "night_cloud"
        elif path == "clear":
            if j_now.hour > 6 and j_now.hour < 17:
                path = "clear_sun"
            else: path = "clear_moon"

        OVERLAY = os.path.join(BASE_DIR, "templates", "icon", path+".png")
        overlay = Image.open(OVERLAY)
        pointer = Image.open(POINTER)
        pointer = pointer.rotate(-i["wd"]+180)

        backgroud.paste(overlay, (i["x1"]-centre_x, i["y1"]-centre_y), overlay)
        
        draw_centered_text(
            draw=draw,
            position=(i["x2"], i["y2"]),
            text=fa_num(i["t"])+"°",
            font=load_font(31),
            fill=get_color(int(i["t"]), _max, _min, _v),
            anchor="mm"
        )

        if i["wd"] != 0:
            backgroud.paste(pointer, (i["x3"]-centre2_x, i["y3"]-centre2_y), pointer)
        else:
            draw_centered_text(
                draw=draw,
                position=(i["x3"], i["y3"]),
                text= fa("آرام"),
                font=load_font(22),
                fill="#88929b",
                anchor="mm"
            )

        draw_centered_text(
            draw=draw,
            position=(i["x4"], i["y4"]),
            text= fa_num(i["h"])+"%",
            font=load_font(25),
            fill="#1e3151",
            anchor="mm"
        )

        draw_centered_text(
            draw=draw,
            position=(1117, 113),
            text= fa(u_time.strftime("%H:%M"))+fa("آخرین آپدیت وضعیت ایستگاه ها: "),
            font=load_font(29),
            fill="#384761",
            anchor="mm"
        )

        return backgroud