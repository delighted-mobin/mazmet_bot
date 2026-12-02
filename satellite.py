from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display
import jdatetime
from datetime import timedelta
import datetime
import os
import requests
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

        "Cookie": "live_xx_history=f8a42194ecacada9cf7a6e644ac800b3c1084a3690ea5857023834ef2ab885f7a%3A2%3A%7Bi%3A0%3Bs%3A15%3A%22live_xx_history%22%3Bi%3A1%3Ba%3A1%3A%7Bi%3A0%3Bi%3A5843835%3B%7D%7D; euconsent-v2=CQumbsAQumbsAAGABCENC7FgAP_gAEPgAAYgKGhBBCpNTWEAODBVAJAASYAU19gBIEQAAACAAAAFAAMA4IAA0QECAAQAAAAAAAAAg1ABAAAAEABEAEAAAAAEAABEAEQQgBAIAAAAAAEQQgBACAgAAAAAGAAIAAAJAAAAkACAIQKEAEAgAIACCAAAAIABAACAAAMACAA4QBAAAAIAAIBAAAIAEAKBAAEAAQgIAAAAAAAAACBQQAAAoAAAAAAABCCqcAoAEgAKgBHAEpAQgA_sCN4ErQKEAVTAMCQIgAKgAXAA4ACAAGQARQAmABvAD8AISAQwBEgCOAE0AMOAfYB-gEUAI0ASIAuYBegDFAG0ANwAcQBNIChwF5gMNAauA5MB44EIQJqgUICAAwD-gQMAhcOgQgAVAA4ACAAEgAMgAmABvAD9AIYAiQBNADDgH2AfsBFAEWAJEAXMAvIBigDaAG4AOIAhABF4CZAE0gKHAXmAw0BlgDVwHJgPHAloBNUcAIAAuAFAAvQB_QGmgNzAf2BAwhAKADeAH4AigBIgCUgFzAMUAbQBNIDxyAAEB_ZKAcABwAEgATIBDAESAI4AfgBcwDFAHEAQgAi8BeYEIQJqkwAIAKiQAIAC4DLCkB0ACoAHAAQAAyACYAH6AQwBEwD8AP0AiwBIgC5gF5AMUAbQA3ABxAEXgJpAUOAvMBhoDLAHJgPFAeOBCECHIEOwJqlAA4ACgALgBQAC2APsBuYEDC0AMAvQChwHjgAA.IKphBBCpNTWEEODBVAJAASYAU19gBIEQAAACAAAAFAAMA4IAA0QECAAQAAAAAAAAAg1ABAAAIEABEAEAAAAAEAABkAEQQgBAIAAAAAAEQQgBACAgAAAAAGAAIAAAJAAAAkACAIQKEAEAgAIAiCAAAAIABAACAAAMAGAA4QBAAAAIAgIBAAAJAEAKBAAEAAQgIAAAAAAAAACBQQAAAoAAAAAAABCAAAAAAAAAAAIA.YAAAAAAAAAAA; consentUUID=c781cc69-c254-4a37-a1de-340539d5ebc8_62; consentDate=2026-12-02T12:41:20.833Z; _ga=GA1.1.247870524.1796215282; live_xx_timezone=43da3ada197cd297f70801c9a50d1ca4a705606a30050dca515cc76875fd4c67a%3A2%3A%7Bi%3A0%3Bs%3A16%3A%22live_xx_timezone%22%3Bi%3A1%3Bs%3A11%3A%22Asia%2FTehran%22%3B%7D; cto_bundle=TatyHV95R0xTMSUyQmN4Q2V3cmZ6MElHdjNaeGZndWR5R3dQT3NMd25GbEVpTGNHYnlZcnRkdkUzUyUyRmE2UWxMMk50bzdZbTh4SHNzc2E5UFdmWm9wWkUlMkJUZXF6NDZZZ3hQdmdZTFMlMkYwRjZCZ2hPJTJCRWFRbFNvSHl3THc2WEEzb0lPa09FemtSZFRXdkFKNUdZQUpoTVV6SDlRRnVBJTNEJTNE; cto_bidid=uoYLwF9BSVhFSTB5czNNYVE4VFdJaUVIcmZPUWhMeEVTZmpQNVIwaUp5UWJGcGpIRG91JTJGcjVTM0xYekJIa1VWWDhPbUJ3aFFKUTVKJTJGNGN3SEZWeURlb0FwUXVUNjRqRG4xOVFpMERPQ2o1SnRMVkhnYSUyQnNxbHFtJTJCSHVyQ3VXOXJyeHl0; ak_bmsc=03903A2EAE0F4FE81703F53FBD2A236A~000000000000000000000000000000~YAAQLwEQAltXdTGiAQAAVORBNwIzgAAB1qDcIBo5/gbX+26DW/Wg01FVNRu088tZcI+4+nsk1KA/K9x7Z7rq2ziedrLUWSnojnaAGm8n3Nwvrdqw8ZrcURJJFDFUc1Ho30nSA8PefSVSMBDoMQBDwDADkjy8wUt6gCTktCivlpIXqE6R/QEIzAHh7PE087apJBs+Kn5A5+6xFUt0wSFB/Iv2vp/1yIv2Mi6NfxdApAi8VdXRtD4ptqx3XwVeDHaJh1BorlQYciLeijQ9HYydi60stD7SQlr+cFxcQOBk/tzDlWuSiq9Bz1ZYOYWv/S7miGwnz7RwWPN1MGiBZpH40tMn/uGzYFbqBp0CrH1c+tIozN/2/9L/oFb0342touXpv/ORiDWFVDaPrx9zcuhTfMxJkhKq3KIH; __gads=ID=6caaad2934f48fc6:T=1796215284:RT=1796225420:S=ALNI_MbGlE9Cz-f1icHC7n_qDWVGLCClog; __gpi=UID=00001652d24a31cf:T=1796215284:RT=1796225420:S=ALNI_MYielEPEI1P7rAYMmX2dv2_7zo5Bg; __eoi=ID=d455e217385356fb:T=1796215284:RT=1796225420:S=AA-Afjb45CiSHydclCE-CHtE7nQ4; _ga_X9W1CPMBES=GS2.1.s1796225424$o3$g1$t1796225430$j54$l0$h0; _live_xx_csrf_image=c05b8cb6c822ebc165c24d67036d64512ca934139c68eedcdb6ef90c59a86a25a%3A2%3A%7Bi%3A0%3Bs%3A19%3A%22_live_xx_csrf_image%22%3Bi%3A1%3Bs%3A40%3A%22e568d536b194c4f104de1f3e47e8ede097de3249%22%3B%7D; _ga_QG7QP1Q83G=GS2.1.s1796215282$o1$g1$t1796225435$j44$l0$h0"
    }

    resp = None
    res = "ok"
    ii = 0
    now:datetime = datetime.now() - timedelta(hours=3, minutes=35)
    hour,min = now.hour, now.minute

    if min >= 10:
        min = str(min)
        if int(min[1:]) >= 0 and int(min[1:]) < 5:
            min = int(min) - int(min[1:])
        elif int(min[1:]) >= 5 and int(min[1:]) <= 9:
            min = int(min) - (int(min[1:]) - 5)
    else:
        min = int(f"{min}0")

    import time
    while(res != "<Response [200]>" and ii <= 25):
        time.sleep(0.42)
        ii+=1
        resp = requests.get(f"https://img2.meteologix.com/images/data/cache/blitze/blitze_{now.strftime("%Y_%m_%d")}_15569_{hour}{min}.png", headers=headers, timeout=20)
        res = str(resp)
        print(resp)

    TEMPLATE_PATH = os.path.join(BASE_DIR, "templates", "lighting_mazandaran.png")
    backgroud = Image.open(TEMPLATE_PATH).convert("RGBA")
    overlay = Image.open(BytesIO(resp.content)).convert("RGBA")

    backgroud.alpha_composite(overlay, (0, 0))

    return backgroud