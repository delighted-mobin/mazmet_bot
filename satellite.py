from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display
import jdatetime
from datetime import timedelta
import datetime as dt,datetime
import os
import requests
import httpx
import main as main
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
    try:

        for x,i in enumerate(main.caching):
                if i["key"] == "lighting":
                    d,_d = dt.datetime.now(), main.caching[x]["last_use"]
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

        while(ii <= 5):
            async with httpx.AsyncClient() as client:
                res = await client.get(f"https://meteologix.com/cy/satellite/mazandaran/satellite-hd-15min/{now.strftime("%Y%m%d")}-{hour}{min}z.html", headers=headers, timeout=20)
                #res = await client.get(f"https://meteologix.com/lightning/mazandaran/{now.strftime("%Y%m%d")}-{hour}{min}z.html", headers=headers, timeout=20)
                resp = await client.get(f"https://img2.meteologix.com/images/data/cache/blitze/blitze_{now.strftime("%Y_%m_%d")}_15569_{hour}{min}.png",timeout=20, headers=headers)

            if str(resp) == "<Response [200]>":
                ii = 6
            else:
                ii += 1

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

        now_caption = dt.datetime.strptime(f"{now.year}/{now.month}/{now.day} {hour}:{min}","%Y/%m/%d %H:%M")

        main.caching.append({"key": "lighting", "item": [backgroud, now_caption], "last_use": dt.datetime.now()})

        return backgroud, now_caption
    except Exception as e:
        print(e)
        return e


async def do_satellit(mode, times, tafkik, datetime:datetime, period):
    try:
        for x,i in enumerate(main.caching):
            if i["key"] == f"satellite_{mode}":
                d,_d = dt.datetime.now(), main.caching[x]["last_use"]
                diff = d - _d
                
                if diff.total_seconds() > 200:
                    break
                else:
                    return main.caching[x]["item"]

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
        ii = 5
        link = ["",""]
        description = ""
        path = ""

        links = [
            "img6",
            "img5",
            "img3"
        ]

        now:datetime = datetime.now() - timedelta(minutes=period)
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
            description = fa(" دقیقه ")+fa_num(15)+fa("ماهواره HD - آپدیت هر ")
        elif mode == "CT-15":
            link[0] = f"https://meteologix.com/cy/satellite/mazandaran/top-alert-15min/{now.strftime("%Y%m%d")}-{hour}{min}z.html"
            link[1] = f"https://img5.meteologix.com/images/data/cache/sat/sat_{now.strftime("%Y_%m_%d")}_{hour}_{min}_15569_126.jpg"
            description = fa(" دقیقه ")+fa_num(15)+fa("ماهواره قله ابر - آپدیت هر ")
            path = "_cloudtop"
        elif mode == "CR-10":
            link[0] = f"https://meteologix.com/cy/satellite/mazandaran/satellite-color-5min-en/{now.strftime("%Y%m%d")}-{hour}{min}z.html"
            link[1] = f"https://img5.meteologix.com/images/data/cache/sat/sat_{now.strftime("%Y_%m_%d")}_{hour}_{min}_15569_122.jpg"
            description = fa(" دقیقه ")+fa_num(5)+fa("ماهواره رنگی - آپدیت هر ")
        elif mode == "NT-10":
            link[0] = f"https://meteologix.com/cy/satellite/mazandaran/satellite-nature-5min/{now.strftime("%Y%m%d")}-{hour}{min}z.html"
            link[1] = f"https://img6.meteologix.com/images/data/cache/sat/sat_{now.strftime("%Y_%m_%d")}_{hour}_{min}_15569_131.jpg"
            description = fa(" دقیقه ")+fa_num(5)+fa("ماهواره طبیعی - آپدیت هر ")
        elif mode == "FG-15":
            link[0] = f"https://meteologix.com/cy/satellite/mazandaran/satellite-fog-check-15min-en/{now.strftime("%Y%m%d")}-{hour}{min}z.html"
            link[1] = f"https://img6.meteologix.com/images/data/cache/sat/sat_{now.strftime("%Y_%m_%d")}_{hour}_{min}_15569_134.jpg"
            description = fa(" دقیقه ")+fa_num(15)+fa("ماهواره مه - آپدیت هر ")
        else:
            pass

        session = requests.session()
        session.headers.update(headers)

        # res = session.get(f"https://meteologix.com/cy/satellite/mazandaran/satellite-hd-15min/{now.strftime("%Y%m%d")}-{hour}{min}z.html", headers=headers, timeout=20)
        # res = session.get(f"https://img5.meteologix.com/images/data/cache/sat/sat_{now.strftime("%Y_%m_%d")}_{hour}_{min}_15569_125.jpg", headers=headers, timeout=20)
        # res = session.get(f"https://img2.meteologix.com/images/data/cache/blitze/blitze_{now.strftime("%Y_%m_%d")}_15569_{hour}{min}.png",timeout=20, headers=headers)
   
        res = session.get(link[0], headers=headers, timeout=20)
        res = session.get(f"https://img5.meteologix.com/images/data/cache/sat/sat_{now.strftime("%Y_%m_%d")}_{hour}_{min}_15569_125.jpg", headers=headers, timeout=20)
        resp = session.get(link[1], headers=headers, timeout=20)

        if str(resp) != "<Response [200]>":
            for i in links:
                l = f"https://{i}{link[1][12:]}"

                resp = session.get(l, headers=headers, timeout=20)
                if str(resp) == "<Response [200]>":
                    break

        if str(resp) != "<Response [200]>":
            n = datetime.datetime.strptime(f"{now.year}/{now.month}/{now.day} {hour}:{min}", "%Y/%m/%d %H:%M") - timedelta(minutes=period-2)
            _h = n.hour
            _m = n.minute

            for x in times:
                if _m >= x["b_time"][0] and _m < x["b_time"][1]:
                    _m = x["r_time"]
                    break

            if _h < 10:
                _h = f"0{_h}"

            for i in links:
                #link[0]:
                #0-47 = url
                #47-73 = sattel name
                #73-86 = date
                #86- = z.file format

                #link[1]:
                #0-12 = img code
                #12-54 = url
                #54-70 = date
                #70- = code
                l1 = f"{link[1][:73]}{n.strftime("%Y%m%d")}-{_h}{_m}{link[1][86:]}"
                l = f"https://{i}{link[1][12:54]}{n.strftime("%Y_%m_%d")}_{_h}_{_m}{link[1][70:]}"

                res =  session.get(l1, headers=headers, timeout=20)                
                resp = session.get(l, headers=headers, timeout=20)
                if str(resp) == "<Response [200]>":
                    break 

        # if str(resp) != "<Response [200]>":
        #     for i in links:
        #         n = datetime.datetime.strptime(f"{now.year}/{now.month}/{now.day} {hour}:{min}", "%Y/%m/%d %H:%M") - timedelta(minutes=period)
        #         l = f"https://{i}{link[1][12:]}"
        #         resp = session.get(l, headers=headers, timeout=20)
        #         if str(resp) == "<Response [200]>":
        #             break

        # async with httpx.AsyncClient() as client:
        #     res = await client.get(f"https://meteologix.com/lightning/mazandaran/{now.strftime("%Y%m%d")}-{hour}{min}z.html", headers=headers, timeout=20)
        #     resp = await client.get(f"https://img2.meteologix.com/images/data/cache/blitze/blitze_{now.strftime("%Y_%m_%d")}_15569_{hour}{min}.png",timeout=20, headers=headers)
        #     res = await client.get(link[0], headers=headers, timeout=20)
        #     resp = await client.get(link[1], headers=headers, timeout=20)

        #     res = str(resp)

        # while(ii <= 5):
            # async with httpx.AsyncClient() as client:
            #     res = await client.get(f"https://meteologix.com/lightning/mazandaran/{now.strftime("%Y%m%d")}-{hour}{min}z.html", headers=headers, timeout=20)
            #     resp = await client.get(f"https://img2.meteologix.com/images/data/cache/blitze/blitze_{now.strftime("%Y_%m_%d")}_15569_{hour}{min}.png",timeout=20, headers=headers)
            #     res = await client.get(link[0], headers=headers, timeout=20)
            #     resp = await client.get(link[1], headers=headers, timeout=20)


            # if res == "<Response [200]>":
            #     ii = 6
            # else:
            #     now = datetime.strptime(f"{now.year}/{now.month}/{now.day} {hour}:{min}","%Y/%m/%d %H:%M") - timedelta(hours=15)
            #     hour, min = now.hour, now.minute
            #     for i in times:
            #         if min >= i["b_time"][0] and min < i["b_time"][1]:
            #             min = i["r_time"]
            #             break

            #     if hour < 10:
            #         hour = f"0{hour}"

            #     ii += 1

        backgroud = Image.open(os.path.join(BASE_DIR,"templates",f"satellite_mazandaran{path}.png")).convert("RGBA")
        draw = ImageDraw.Draw(backgroud)

        draw_centered_text(
            draw=draw,
            position=(744,640),
            text=description,
            font=load_font(15),
            fill="#10131A",
            anchor="rm"
        )

        draw_centered_text(
            draw=draw,
            position=(14,640),
            text=fa(f"Run {now.year}/{now.month}/{now.day} {hour}:{min} UTC"),
            font=load_font(20),
            fill="#10131A",
            anchor="lm"
        )


        overlay = Image.open(BytesIO(resp.content)).convert("RGBA")
        new = Image.new(mode="RGBA", size=(760,760)).convert("RGBA")
        new.alpha_composite(overlay, (0,0))
        new.alpha_composite(backgroud, (0,0))
        
        now_caption = dt.datetime.strptime(f"{now.year}/{now.month}/{now.day} {hour}:{min}","%Y/%m/%d %H:%M")

        main.caching.append({"key": f"satellite_{mode}", "item": [new, now_caption], "last_use": dt.datetime.now()})
        return new,now_caption
    except Exception as e:
        print(e)
        return e