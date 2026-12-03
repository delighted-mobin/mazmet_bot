from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display
import jdatetime
from datetime import timedelta
import datetime
import os
import requests
import httpx
from io import BytesIO

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(BASE_DIR, "fonts","Vazirmatn-RD-Bold.ttf")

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

async def do_lighting(datetime:datetime):

    client = httpx.AsyncClient(
        timeout=10,
        limits=httpx.Limits(
            max_connections=30,
            max_keepalive_connections=20
        )
    )

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/158.0.0.0 Safari/537.36"
        ),

        "Accept": (
            "image/avif,image/webp,image/apng,image/svg+xml,"
            "image/*,*/*;q=0.8"
        ),

        "Accept-Language": "en-US,en;q=0.9,fa;q=0.8,ar;q=0.7",

        "Referer": "https://meteologix.com/",

        "Sec-CH-UA": (
            '"Chromium";v="158", "Not.A/Brand";v="24", '
            '"Google Chrome";v="158"'
        ),

        "Sec-CH-UA-Mobile": "?0",

        "Sec-CH-UA-Platform": '"Windows"',

        "Sec-Fetch-Dest": "image",

        "Sec-Fetch-Mode": "no-cors",

        "Sec-Fetch-Site": "same-site",

        "Priority": "i",
    }

    resp = None
    res = "ok"
    ii = 0
    now:datetime = datetime.now() - timedelta(minutes=5)
    hour,min = now.hour, now.minute

    if min >= 10:
        min = str(min)
        if int(min[1:]) >= 0 and int(min[1:]) < 5:
            min = int(min) - int(min[1:])
        elif int(min[1:]) >= 5 and int(min[1:]) <= 9:
            min = int(min) - (int(min[1:]) - 5)
    else:
        min = str(min)
        if int(min) >= 0 and int(min) < 5:
            min = int(min) - int(min)
        elif int(min) >= 5 and int(min) <= 9:
            min = int(min) - (int(min) - 5)
    
        min = f"0{min}"
        
    if hour < 10:
        hour = f"0{hour}"


    # client = requests.session()
    # client.headers.update(headers)
    # res = client.get(f"https://meteologix.com/lightning/kohgiluyeh-and-buyer-ahmad/20261203-1735z.html", timeout=20, headers=headers)
    # resp = client.get(f"https://img6.meteologix.com/images/data/cache/blitze/blitze_2026_12_03_15565_1735.png", headers=headers, timeout=20)

    page_url = "https://meteologix.com/lightning/kohgiluyeh-and-buyer-ahmad/20261203-1735z.html"

    image_url = "https://img6.meteologix.com/images/data/cache/blitze/blitze_2026_12_03_15565_1735.png"

    with httpx.Client(
        follow_redirects=True,
        timeout=30
    ) as client:

        page = client.get(
            page_url,
            headers={
                "User-Agent": "Mozilla/5.0"
            }
        )

        print("PAGE STATUS:", page.status_code)
        print("PAGE COOKIES:", client.cookies)
        print("PAGE SET-COOKIE:", page.headers.get_list("set-cookie"))

        response = client.get(
            image_url,
            headers={
                "User-Agent": "Mozilla/5.0",
                "Referer": page_url,
                "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8"
            }
        )

        print("\nIMAGE STATUS:", response.status_code)
        print("CONTENT TYPE:", response.headers.get("content-type"))
        print("CONTENT LENGTH:", len(response.content))
        print("SERVER:", response.headers.get("server"))
        print("CACHE:", response.headers.get("cache-control"))
        print("REDIRECTS:", [str(r.url) for r in response.history])
        print("FINAL URL:", response.url)
        print("PNG SIGNATURE:", response.content[:8])
        print("RESPONSE BODY:", response.text[:500]
            if "text" in response.headers.get("content-type", "")
            else "Binary response")



    # import time
    # while(ii <= 5):
    #     async with httpx.AsyncClient() as client:
    #         res = await client.get(f"https://meteologix.com/lightning/markazi/{now.strftime("%Y%m%d")}-{hour}{min}z.html", headers=headers, timeout=20)
    #         res = await client.get(f"https://meteologix.com/lightning/markazi/{now.strftime("%Y%m%d")}-{hour}{min}z.html", headers=headers, timeout=20)
    #         res = await client.get(f"https://meteologix.com/lightning/mazandaran/{now.strftime("%Y%m%d")}-{hour}{min}z.html", headers=headers, timeout=20)


    #         resp = await client.get(f"https://img2.meteologix.com/images/data/cache/blitze/blitze_{now.strftime("%Y_%m_%d")}_15569_{hour}{min}.png",timeout=20, headers=headers)
    #         i = 6
            
    #         # res = str(resp)
    #         # if res == "<Response [200]>":
    #         #     ii = 6
    #         # else: ii += 1


    TEMPLATE_PATH = os.path.join(BASE_DIR, "templates", "lighting_mazandaran.png")
    backgroud = Image.open(TEMPLATE_PATH).convert("RGBA")
    draw = ImageDraw.Draw(backgroud)

    draw_centered_text(
        draw=draw,
        position=(744,640),
        text=fa(f"Run {now.year}/{now.month}/{now.day} {hour}:{min} UTC"),
        font=load_font(15),
        fill="#060D1A",
        anchor="rm"
    )

    draw_centered_text(
        draw=draw,
        position=(14,640),
        text=fa(f": مدت زمان گذشته از ثبت رعد و برق بر اساس رنگ (دقیقه)"),
        font=load_font(20),
        fill="#060D1A",
        anchor="lm"
    )
    try:
        overlay = Image.open(BytesIO(resp.content)).convert("RGBA")
    except:
        pass

    backgroud.alpha_composite(overlay, (0, 0))

    return backgroud

async def do_satellit(mode, times, tafkik):
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/158.0.0.0 Safari/537.36"
        ),

        "Accept": (
            "image/avif,image/webp,image/apng,image/svg+xml,"
            "image/*,*/*;q=0.8"
        ),

        "Accept-Language": "en-US,en;q=0.9,fa;q=0.8,ar;q=0.7",

        "Referer": "https://meteologix.com/",

        "Sec-CH-UA": (
            '"Chromium";v="158", "Not.A/Brand";v="24", '
            '"Google Chrome";v="158"'
        ),

        "Sec-CH-UA-Mobile": "?0",

        "Sec-CH-UA-Platform": '"Windows"',

        "Sec-Fetch-Dest": "image",

        "Sec-Fetch-Mode": "no-cors",

        "Sec-Fetch-Site": "same-site",

        "Priority": "i",
    }

    resp = None
    res = "ok"
    ii = 0
    link = ["",""]

    now = datetime.datetime.now() - timedelta(hours=3, minutes=45)
    hour,min = now.hour, now.minute

    # limits = [
    #     {"b_time": [0,15], "r_time": "00"},
    #     {"b_time": [15,30], "r_time": "15"},
    #     {"b_time": [30,45], "r_time": "30"},
    #     {"b_time": [45,60], "r_time": "45"},
    # ]

    for i in times:
        if min >= i["b_time"][0] and min < i["b_time"][1]:
            min = i["r_time"]
            break

    if hour < 10:
        hour = f"0{hour}"

    if mode == "HD-15":
        link[0] = f"https://meteologix.com/cy/satellite/mazandaran/satellite-hd-15min/{now.strftime("%Y%m%d")}-{hour}{min}z.html"
        link[1] = f"https://img5.meteologix.com/images/data/cache/sat/sat_{now.strftime("%Y_%m_%d")}_{hour}_{min}_15569_125.jpg"
    else:
        pass

    while(ii <= 5):
        async with httpx.AsyncClient() as client:
            res = client.get(link[0], headers=headers, timeout=20)
            resp = client.get(link[1], headers=headers, timeout=20)

            res = str(resp)
        if res == "<Response [200]>":
            ii = 6
        else:
            now = datetime.datetime.now() - timedelta(hours=4)
            hour, min = now.hour, now.min
            for i in times:
                if min > i["b_time"][0] and min < i["b_time"][1]:
                    min = i["r_time"]
                    break

            if hour < 10:
                hour = f"0{hour}"

            ii += 1

    backgroud = Image.open(BASE_DIR,"templates","satellite_mazandaran.png").convert("RGBA")
    draw = ImageDraw.Draw(backgroud)

    draw_centered_text(
        draw=draw,
        position=(744,640),
        text=fa(f"Run {now.year}/{now.month}/{now.day} {hour}:{min} UTC"),
        font=load_font(15),
        fill="#10131A",
        anchor="rm"
    )

    draw_centered_text(
        draw=draw,
        position=(14,640),
        text=fa(f"ماهواره HD - آپدیت 15 دقیقه"),
        font=load_font(20),
        fill="#10131A",
        anchor="lm"
    )

    overlay = Image.open(BytesIO(resp.content)).convert("RGBA")
    new = Image.new(mode="RGBA", size=(760,760)).convert("RGBA")
    new.alpha_composite(overlay, (0,0))
    new.alpha_composite(backgroud, (0,0))

    return new