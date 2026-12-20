import json
import os
import httpx
import os
import sql as sql
import datetime 
from datetime import timedelta
import jdatetime
import rain
import stations as st
import satellite
from io import BytesIO
import ast

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse

TOKEN = os.environ.get("BOT_TOKEN", "")
WEBHOOK = os.environ.get("WEBHOOK", "")
TELEGRAM_API = f"https://api.telegram.org/bot{TOKEN}"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

caching = [
    {"itme": None, "key": "", "last_use": datetime.datetime.now()}
]

@asynccontextmanager
async def lifespan(app: FastAPI):
    await sql.connect_db()
    app.state.http = httpx.AsyncClient(timeout=15)
    yield
    await app.state.http.aclose()

app = FastAPI(lifespan=lifespan)

async def telegram_request(method, data, files=None):
    if not TOKEN:
        print("BOT_TOKEN is not set.")
        return None

    try:
        response = None
        if files == None:
            response = await app.state.http.post(
                f"{TELEGRAM_API}/{method}",
                json=data
            )
        else:
            response = await app.state.http.post(
                f"{TELEGRAM_API}/{method}",
                data=data,
                files=files
            )            
        
        if response.status_code != 200:
            print("Telegram Error:", response.text)

        response.raise_for_status()
        return response.json()

    except Exception as e:
        print("Telegram API Error:", e)
        return None

async def send_reply(chat_id, message_id, text):
    return await telegram_request(
        "sendMessage",
        {
            "chat_id": chat_id,
            "text": text,
            "reply_to_message_id": message_id
        }
    )

async def send_message(chat_id, text):
    return await telegram_request(
        "sendMessage",
        {
            "chat_id": chat_id,
            "text": text
        }
    )

async def send_message_data(data):
    return await telegram_request(
            "sendMessage",data
        )

async def delete_message(chat_id, message_id):
    return await telegram_request(
        "deleteMessage",
        {
            "chat_id": chat_id,
            "message_id": message_id
        }
    )

async def edit_message(data):
    try:
        return await telegram_request(
            "editMessageText",data
        )
    except Exception as e:
        return str(e)

async def setWebhook(token, secret) -> list:
    try:
        response = await app.state.http.post(f"https://api.telegram.org/bot{token}/setWebhook?url={WEBHOOK}")
        return response.json()
    except Exception as e:
        return str(e)

# async def get_status(msg):
#     try:
#         status = await db.get_status(eq="user_id", eq_value=int(msg.user.id))
#         if len(status) != 0:
#             return str(status[0].get("status","main"))
#         else:
#             if msg.user.id != 0:
#                 await db.insert(data={
#                     "name": f'{msg.user.first_name} {msg.user.last_name}',
#                     "username": str(msg.user.username),
#                     "user_id": int(msg.user.id)
#                 })
#                 return "main"
#         return "none"

#     except Exception as e:
#         return str(e)

async def get_data(mode = 0) -> list:
    for x,i in enumerate(caching):
        if i["key"] == "data":
            d,_d = datetime.datetime.now(), caching[x]["last_use"]
            diff = d - _d
            
            if diff.total_seconds() > 240:
                del caching[x]
                break
            else:
                return caching[x]["item"]

    stations = []

    if mode == 0:
        try:
            response = await app.state.http.post("https://webapp.irimo.ir/metapi/msglist.php")
            resp = response.json()
            
            for data in resp:
                if data["province"] == "Mazandaran":
                    stations.append(
                        {
                            "name": data.get("station", "نامشخص"),
                            "rain_24": float(data.get("rrr24", 0)),
                            "rain_6": float(data.get("rrr6", 0)),
                            "temp": float(data.get("t", 0)),
                            "t_min": float(data.get("t_min", 0)),
                            "t_max": float(data.get("t_max", 0)),
                            "lat": float(data.get("lat", 0)),                    
                            "lon": float(data.get("lon", 0)),
                            "data_time": data.get("data_time", "2026/00/00 00:00")
                        }
                    )

            caching.append({"key": "data", "item": stations, "last_use": datetime.datetime.now()})
            return stations
        except Exception as e:
            await get_data(1)
            return
    elif mode == 1:
        try:
            resp = await app.state.http.post("https://webapp.irimo.ir/metapi/public.json")
            _data = resp.json()

            for x,i in enumerate(_data):
                if i["province_id"] == 2 and i["rrr24"] != None:
                    stations.append(
                        {
                            "name": str(i.get("local_station", "نامشخص")),
                            "rain_24": float(str(i.get("rrr24", 0))),
                            "rain_6": float(str(i.get("rrr6", 0))),
                            "temp": float(str(i.get("t", 0))),
                            "t_min": float(str(i.get("t_min", 0))),
                            "t_max": float(str(i.get("t_max", 0))),
                            "lat": float(str(i.get("lat", 0))),                    
                            "lon": float(str(i.get("lon", 0))),
                            "data_time": str(i.get("data_time", "2026/00/00 00:00"))
                        })

            caching.append({"key": "data", "item": stations, "last_use": datetime.datetime.now()})
            return stations
        except Exception as e:
            stations = await get_data(3)
            return stations
    elif mode == 2:
        try:
            resp = await app.state.http.post("https://webapp.irimo.ir/metapi/public.json")
            _data = resp.json()

            for x,i in enumerate(_data):
                if i["province_id"] == 2 and i["rrr24"] != None:
                    stations.append({
                        "local_station": str(i["local_station"] if i["local_station"] != None else "دریافت نشد"),            
                        "t": float(i["t"] if i["t"] != None else 0.0), #temp
                        "u": int(float(i["u"] if i["u"] != None else 0)), #humidity
                        "dd": int(float(i["dd"] if i["dd"] != None else 0)), #wind degree
                        "weather": int(i["weather"] if i["weather"] != None else 0), #weather
                        "t_min": float(i["t_min"] if i["t_min"] != None else 0.0), 
                        "t_max": float(i["t_max"] if i["t_max"] != None else 0.0),
                        "u_min": int(float(i["u_min"] if i["u_min"] != None else 0)),
                        "u_max": int(float(i["u_max"] if i["u_max"] != None else 0)),
                        "rain_24": float(i["rrr24"] if i["rrr24"] != None else 0.0),
                        "rain_6": float(i["rrr6"] if i["rrr6"] != None else 0.0),
                        "vv": int(float(i["vv"] if i["vv"] != None else 0)), #visible
                        "ff": int(float(i["ff"] if i["ff"] != None else 0)), # wind speed
                        "tf": float(i["tf"] if i["tf"] != None else 0.0), #soil temp
                        "td": float(i["td"] if i["td"] != None else 0.0), #dew temp
                        "p": float(i["p"] if i["p"] != None else 0.0), #pressure
                        "p0": float(i["p0"] if i["p0"] != None else 0.0), #station pressure
                        "pqnh": float(i["pqnh"] if i["pqnh"] != None else 0.0), ##sea pressure
                        "lat": float(i["lat"] if i["lat"] != None else 0.0),
                        "lon": float(i["lon"] if i["lon"] != None else 0.0),
                        "ascii": str(i["ascii"] if i["ascii"] != None else "گزارش نشده"),
                        "wmo_code": int(i["wmo_code"] if i["wmo_code"] != None else 0),
                        "data_time": str(i["data_time_text"] if i["data_time_text"] != None else "2026-01-01 00:00")
                    })

            caching.append({"key": "data", "item": stations, "last_use": datetime.datetime.now()})
            return stations
        except Exception as e:
            stations = await get_data(3)
            return stations       
    elif mode == 3:
        stations = await sql.output("SELECT public_data,date FROM public")
        return stations

async def cache(mode:str, key:str, period:int):
    match mode:
        case "check":
            res = await sql.output(f"SELECT date,message_id FROM cache WHERE key = '{key}'")
            if len(res) > 0:
                dt = datetime.datetime.strptime(str(res[0][0]), "%Y/%m/%d %H:%M")
                now = datetime.datetime.now() + timedelta(hours=3, minutes=30)
                hm_last = (dt.hour * 60) + (dt.minute)
                hm_now = (now.hour * 60) + (now.minute)

                if (hm_now - hm_last) >= period:
                    return ["check_false", res[0][1]]
                else: return ["check_true", res[0][1]]
            else:
                return ["check_failed", 0]

async def check_cache(key):
    for x,i in enumerate(caching):
        if i["key"] == key:
            return x

    return False

async def do_cahce(index = 0, period = 240):
    d,_d = datetime.datetime.now(), caching[index]["last_use"]
    diff = d - _d

    if diff.total_seconds() > period:
        return True
    else:
        return caching[index]["item"]

async def check_ismember(channel_id, msg, send = True):
    try:
        res = await telegram_request("getChatMember", data={
            "chat_id": channel_id,
            "user_id": msg.user.id
        })

        is_member = res.get("result",{}).get("status", "member") in ["administrator", "creator", "member", "restricted"]
        if is_member == False:
            if send == True:
                await telegram_request("sendMessage", 
                    data={
                        "chat_id": msg.chat_id, 
                        "parse_mode": "HTML",
                        "text": "<b>برای استفاده از ربات ابتدا باید در کانال هواشناسی مازندران ودر عضو شوید ❗️</b>",

                        "reply_markup": {
                            "inline_keyboard": [
                                [
                                    {"text": "🌐 عضویت", "url": "https://t.me/Mazandaran_Weather", "style": "primary"}
                                ],
                                [
                                    {"text": "🔍 بررسی عضویت", "callback_data": "member_check", "style": "success"},
                                ]
                            ]
                        }
                    }
                )
            return False
        return True
    except Exception as e:
        return True

async def update_data_schedule():
    app.state.http = httpx.AsyncClient(timeout=15)
    data = await get_data()
    db = await sql.connect_db()
    await sql.input("UPDATE public SET public_data = ?, date = ?", (str(data),str(datetime.datetime.now().strftime("%Y/%m/%d %H:%M"))), db)

@app.get("/")
async def index():
    return PlainTextResponse("ok good")

@app.post("/")
async def webhook(request: Request):

    update = await request.json()
    message = update.get("message", {}) or update.get("edited_message", {})

    class msg:
        chat_id = message.get("chat",{}).get("id",0)
        message_id = message.get("message_id",0)
        class user:
            user = message.get("from", {})
            id = user.get("id", 0)
            first_name = user.get("first_name", "")
            last_name = user.get("last_name", "")
            username = user.get("username","")
        chat_type = message.get("chat",{}).get("type","")
        text = str(message.get("text", ""))

    # f = [False, 0]
    # for x,i in enumerate(user):
    #     if i.get("id", 0) != msg.user.id:
    #         f[0] = False
    #     else:
    #         f[0] = True
    #         f[1] = x
    #         break

    # if f[0] == False:
    #     user.append({"id": msg.user.id, "count": 1, "last_use": datetime.datetime.now()})

    # countiue = True
    # if f[0] == True:
    #     i = f[1]
    #     if user[i]["id"] == msg.user.id:
    #             d = user[i]["last_use"]
    #             _d = datetime.datetime.now()
    #             diff = _d - d
    #             print(diff.total_seconds())
    #             if (diff.total_seconds() < 2):
    #                 countiue = False

    #                 user[i]["count"] = 0
    #                 user[i]["last_use"] = datetime.datetime.now()
    #             else:
    #                 user[i]["count"] = 0
    #                 user[i]["last_use"] = datetime.datetime.now()
    #         else:
    #             user[i]["count"] = user[i]["count"] + 1

    # if countiue == False:
    #     await send_message(msg.chat_id, "don't spamm")
    #     return

    #status = await get_status(msg)



    s = ast.literal_eval(await get_data(3))
    res = {
        "data": ast.literal_eval(s[0]),
        "date": ast.literal_eval(s[1])
    }
    js = json.dumps(res, ensure_ascii=False)
    await send_message(msg.chat_id, str(js))

    if "callback_query" not in update:
        if await check_ismember("@Mazandaran_Weather", msg) == False: 
            await sql.input(f"""
                INSERT INTO users (first_name, last_name, user_id, username, date, chat_id)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id)
                DO UPDATE SET
                    username = excluded.username;
                """, (msg.user.first_name, msg.user.last_name, msg.user.id, msg.user.username, (jdatetime.datetime.now()+timedelta(hours=3, minutes=30)).strftime("%Y/%m/%d %H:%M"), msg.chat_id))
            return
        

    if "callback_query" in update:
        class callback:
            data = update.get("callback_query",{})
            id = data.get("id",0)
            chat_id = data.get("message",{}).get("chat",{}).get("id",0)
            message_id = data.get("message",{}).get("message_id",0)
            button = data.get("data",{})
            class user:
                user = update.get("callback_query",{}).get("from",{})
                id = user.get("id", 0)
                first_name = user.get("first_name", "")
                last_name = user.get("last_name", "")
                username = user.get("username","")

        match callback.button:
            case "member_check":
                if await check_ismember("@Mazandaran_Weather", callback, False) == True:
                    await telegram_request("answerCallbackQuery", {
                        "callback_query_id": callback.id,
                        "text": "عضویت شما تایید شد ✅",
                        "show_alert": False
                    })
                    await telegram_request("deleteMessage", {
                        "chat_id": callback.chat_id,
                        "message_id": callback.message_id
                    })
                    await send_message_data(data={
                        "chat_id": callback.chat_id,
                        "text": (
                            f"سلام <b>{callback.user.first_name}</b> به ربات هواشناسی مازندران خوش آمدید\n"
                            "از منوی زیر میتونید برای دریافت خدمات استفاده کنید"
                        ),
                        "parse_mode": "HTML",
                        "reply_markup": {
                            "inline_keyboard": 
                            [
                                [
                                    {"text": "حساب کاربری", "callback_data": "account", "style": "success"}
                                ]
                            ],
                            "keyboard":
                            [
                                [
                                    {"text": "🌀 وضعیت فعلی مازندران"},
                                ],
                                [
                                    {"text": "🌧 آمار بارش"},
                                    {"text": "🌡 آمار دما"},
                                ],
                                [
                                    {"text": "🛰 تصاویر ماهواره ای"},
                                    {"text": "📊 ایستگاه ها"},
                                ],
                                [
                                    {"text": "🗺 نقشه های پیش بینی"},
                                    {"text": "🗓 پیش بینی آب و هوا"}
                                ]
                            ],
                            "resize_keyboard": True
                        }
                    })
                    return
                else:
                    await telegram_request("answerCallbackQuery", {
                        "callback_query_id": callback.id,
                        "text": "شما هنوز عضو کانال نشدید ❌ ",
                        "show_alert": False
                    })
                    return
                
        if await check_ismember("@Mazandaran_Weather", callback) == False:
            await sql.input(f"""
                INSERT INTO users (first_name, last_name, user_id, username, date, chat_id)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id)
                DO UPDATE SET
                    username = excluded.username;
                """, (msg.user.first_name, msg.user.last_name, msg.user.id, msg.user.username, (jdatetime.datetime.now()+timedelta(hours=3, minutes=30)).strftime("%Y/%m/%d %H:%M"), msg.chat_id))

            return

        match callback.button:
            case "main":
                pass
            case "account":
                text = (
                    f"نام: <b>{callback.user.first_name} {callback.user.last_name}</b>\n"
                    f"یوزنیم: {callback.user.username if callback.user.username != "" else "🟥"}\n"
                    f"آیدی: <code>{callback.user.id}</code>\n"
                    f"اشتراک: ❌"
                )

                await edit_message(data={
                    "chat_id": callback.chat_id,
                    "message_id": callback.message_id,
                    "text": text,
                    "parse_mode": "HTML",
                    "reply_markup": {
                        "inline_keyboard": [
                            [
                                {"text": "بازگشت", "callback_data": "back_1", "style": "danger"}
                            ]
                        ]
                    }
                })
            case "24_rain":
                data = await get_data()
                data.sort(key=lambda x:x["rain_24"], reverse=True)
                dt = jdatetime.datetime.now() + timedelta(hours=3, minutes=30)
                date = dt.strftime("%Y/%m/%d")
                time = dt.strftime("%H:%M")

                text = f"<b>مقدار بارش 24 ساعت گذشته ایستگاه های مازندران:</b>\n\n🗓 {date} {time}\n\n"
                
                for i, _data in enumerate(data):
                    if _data["rain_24"] != 0.0:
                        text += f"{i+1}- {_data["name"]}: ({_data["rain_24"]}) میلی متر\n"

                await edit_message(data={
                    "chat_id": callback.chat_id,
                    "message_id": callback.message_id,
                    "text": text,
                    "parse_mode": "HTML",
                    "reply_markup":
                    {
                        "inline_keyboard":
                        [
                            [
                                {"text": "زمان آخرین آپدیت", "callback_data": "up_time_24", "style": "primary"}
                            ],
                            [
                                {"text": "بازگشت", "callback_data": "back_2", "style": "danger"}
                            ]
                        ]
                    }
                })
            case "6_rain":
                data = await get_data()
                data.sort(key=lambda x:x["rain_6"], reverse=True)
                
                dt = jdatetime.datetime.now() + timedelta(hours=3, minutes=30)
                date = dt.strftime("%Y/%m/%d")
                time = dt.strftime("%H:%M")

                text = f"<b>مقدار بارش 6 ساعت گذشته ایستگاه های مازندران:</b>\n\n🗓 {date} {time}\n\n"
                
                for i, _data in enumerate(data):
                    if _data["rain_6"] != 0.0:
                        text += f"{i+1}- {_data["name"]}: ({_data["rain_6"]}) میلی متر\n"

                await edit_message(data={
                    "chat_id": callback.chat_id,
                    "message_id": callback.message_id,
                    "text": text,
                    "parse_mode": "HTML",
                    "reply_markup":
                    {
                        "inline_keyboard":
                        [
                            [
                                {"text": "زمان آخرین آپدیت", "callback_data": "up_time_6", "style": "primary"}
                            ],
                            [
                                {"text": "بازگشت", "callback_data": "back_2", "style": "danger"}
                            ]
                        ]
                    }                    
                })
            # case t if "__rain" in t:

            case t if "up_time" in t:
                j = t[8:]
                data = await get_data()
                text = "<b>زمان آخرین آپدیت ایستگاه های مازندران:</b>\n\n"
                
                for i, _data in enumerate(data):
                    dt = datetime.datetime.strptime(_data["data_time"], "%Y-%m-%d %H:%M:%S")
                    dt += timedelta(hours=7)
                    text += f"{_data["name"]}: {dt.hour}:{dt.minute}\n"
                
                await edit_message(data={
                    "chat_id": callback.chat_id,
                    "message_id": callback.message_id,
                    "text": text,
                    "parse_mode": "HTML",
                    "reply_markup":
                    {
                        "inline_keyboard":
                        [
                            [
                                {"text": "مقدار بارش" if j == "24" or j == "6" else "مقدار دما", "callback_data": f"{j}_rain" if j == "24" or j == "6" else "now_temp" if j != "maxmin" else "maxmin_temp", "style": "primary"}
                            ],
                            [
                                {"text": "بازگشت", "callback_data": "back_2" if j == "24" or j == "6" else "back_3", "style": "danger"}
                            ]
                        ]
                    }
                })
            case "rain_chart":
                data = await get_data()
                data.sort(key=lambda x:x["rain_24"], reverse=True)

                stations = []
                for d in data:
                    stations.append({"name": d["name"], "rain": float(d["rain_24"])})

                await telegram_request("sendChatAction", {
                    "chat_id": callback.chat_id,
                    "action": "upload_photo"
                })
                
                img = await rain.do_rain(stations)
                buffer = BytesIO()

                img.save(buffer, format="PNG")
                buffer.seek(0)

                await telegram_request("sendPhoto", 
                    data={
                        "chat_id": callback.chat_id, "reply_to_message_id": callback.message_id,
                        "parse_mode": "HTML",
                        "caption": "<b>گزارش بارندگی 24 ساعت اخیر ایستگاه های مازندران</b>\n\n@mazmet_bot - ربات هواشناسی مازندران"
                    },
                    files={
                        "photo": ("report.png", buffer, "image/png")
                    }                     
                )
            case "temp_pic":
                data = await get_data()
                data.sort(key=lambda x:x["temp"], reverse=True)
                text = "<b>"+"<blockquote expandable>:ساعت آخرین آپدیت ایستگاه ها\n"
                stations = []

                for d in data:
                    stations.append({"name": d["name"], "temp": float(d["temp"])})
                    date = datetime.datetime.strptime(d["data_time"], "%Y-%m-%d %H:%M:%S")
                    date += timedelta(hours=7)
                    text += f"{d["name"]}: {date.hour}:{date.minute}\n"

                await telegram_request("sendChatAction", {
                    "chat_id": callback.chat_id,
                    "action": "upload_photo"
                })

                text += "</blockquote></b>\n@mazmet_bot - ربات هواشناسی مازندران"
                img = await rain.do_temp(stations)
                buffer = BytesIO()
                img.save(buffer, format="PNG")
                buffer.seek(0)

                await telegram_request("sendPhoto", 
                    data={
                        "chat_id": callback.chat_id, "reply_to_message_id": callback.message_id,
                        "parse_mode": "HTML",
                        "caption": text
                    },
                    files={
                        "photo": ("report.png", buffer, "image/png")
                    }                     
                )

            case t if "station" in t:
                j = t[8:]
                if j != "all":
                    data = await st.get_station_by_id(int(j))
                    # rf6 = "0"
                    # for i in _data:
                    #     if i["name"] == data["name"]:
                    #         rf6 = i["rain_6"]
                    status = "☀️"
                    for i in ["صاف","پاک","آفتاب","آفتابی"]:
                            if i in data["desc"]:
                                status = "☀️"                    
                    for i in ["نیمه ابری","نیمه","کمی","مقداری","-نامشخص-","نامشخص","وزش","باد"]:
                        if i in data["desc"]:
                            status = "⛅️"
                    for i in ["ابری","مه","رقیق","غلیظ","دمه"]:
                        if i in data["desc"]:
                            status = "☁️"
                    for i in ["باران","شدید","خفیف","سنگین","نرم","ریزه","بارندگی"]:
                        if i in data["desc"]:
                            status = "🌧"

                    wind_s = str(data["wind_speed"]).replace("m","")
                    wind_caption = f"{wind_s} متر بر ثانیه ({int(wind_s)*3.6} کیلومتر بر ثانیه)" if wind_s != "0" else "بدون وزش محسوس - آرام"
                    wind_direction = "شمالی" if data["wind_direction"] < 15 or data["wind_direction"] >= 345 else "شمال شرقی" if  data["wind_direction"] >= 15 and data["wind_direction"] < 75 else "شرقی" if data["wind_direction"] >= 75 and data["wind_direction"] < 105 else "جنوب شرقی " if data["wind_direction"] >= 105 and data["wind_direction"] < 165 else "جنوبی" if data["wind_direction"] >= 165 and data["wind_direction"] < 195 else "جنوب غربی" if data["wind_direction"] >= 195 and data["wind_direction"] < 255 else "غربی" if data["wind_direction"] >= 255 and data["wind_direction"] < 285 else "شمال غربی" if data["wind_direction"] >= 285 and data["wind_direction"] < 345 else "آرام"

                    text = f"<b>📊 وضعیت فعلی ایستگاه هواشناسی {data["name"]}</b>\n\n"
                    text += (
                        f"🗓 زمان گزارش: {data["up_time"].hour}:{data["up_time"].minute} {data["up_time"].year}/{data["up_time"].month}/{data["up_time"].day}\n"
                        f"🌀 وضعیت حاضر: {data["desc"]} {status}\n"
                        f"🌡 دما: °{data["temp"]}\n"
                        f"🌡 دمای احساسی: °{data["feel_temp"]}\n"
                        f"🌧 بارش: {data["rain24"]} میلی متر\n"
                        #f"🌧 بارش 6 ساعته: {rf6} میلی متر\n"
                        f"💧 رطوبت نسبی: {data["humidity"]} درصد\n"
                        f"👁 دید افقی: {f"{data["visibility"]:,} متر" if data["visibility"] != 0 else "گزارش نشده"}\n"
                        f"🔺 دمای بیشینه: °{data["max_temp"]}\n"
                        f"🔹 دمای کمینه: °{data["min_temp"]}\n"
                        f"💨 سرعت باد: {wind_caption}\n"
                        f"🧭 جهت باد: {wind_direction} (°{data["wind_direction"]})\n\n"
                        "@mazmet_bot - ربات هواشناسی استان مازندران"
                    )

                    await telegram_request("sendChatAction", {
                        "chat_id": callback.chat_id,
                        "action": "upload_photo"
                    })

                    img = await st.do_station(j)
                    buffer = BytesIO()
                    img.save(buffer, format="PNG")
                    buffer.seek(0)

                    await telegram_request("sendPhoto", 
                        data={
                            "chat_id": callback.chat_id, "reply_to_message_id": callback.message_id,
                            "parse_mode": "HTML",
                            "caption": text
                        },
                        files={
                            "photo": ("report.png", buffer, "image/png")
                        }                     
                    )
            case "now_temp":
                data = await get_data()
                data.sort(key=lambda x:x["temp"], reverse=True)
                dt = jdatetime.datetime.now() + timedelta(hours=3, minutes=30)
                date = dt.strftime("%Y/%m/%d")
                time = dt.strftime("%H:%M")

                text = f"<b>مقدار دمای آخرین آپدیت ایستگاه های مازندران:</b>\n\n🗓 {date} {time}\n\n"
                
                for i, _data in enumerate(data):
                    text += f"{i+1}- {_data["name"]}: (°{_data["temp"]})\n"


                await edit_message(data={
                    "chat_id": callback.chat_id,
                    "message_id": callback.message_id,
                    "text": text,
                    "parse_mode": "HTML",
                    "reply_markup":
                    {
                        "inline_keyboard":
                        [
                            [
                                {"text": "زمان آخرین آپدیت", "callback_data": "up_time_0", "style": "primary"}
                            ],
                            [
                                {"text": "بازگشت", "callback_data": "back_3", "style": "danger"}
                            ]
                        ]
                    }
                })
            case "maxmin_temp":
                data = await get_data()
                data.sort(key=lambda x:(x["t_max"], x["t_min"]), reverse=True)

                text = "<b>حداقل و حداکثر دمای 24 ساعت گذشته ایستگاه های مازندران:</b>"
                max = [data[0]["name"],data[0]["t_max"]]
                data.sort(key=lambda x:x["t_min"])
                min = [data[0]["name"],data[0]["t_min"]]
                text += f"\n\n<b>🔥حداکثر دما: {max[0]} (°{max[1]})</b>\n<b>🧊حداقل دما: {min[0]} (°{min[1]})</b>\n\n"

                data.sort(key=lambda x:(x["t_max"], x["t_min"]), reverse=True)

                for i, _data in enumerate(data):
                    if _data["name"] == "ساری-فرودگاه دشت ناز":
                        _data["name"] = "فرودگاه دشت ناز"

                    t = 16 - len(f"{i+1}- {_data["name"]}: ")
                    space = ""
                    for x in range(t):
                        space += " "
                    text += f"- {_data["name"]}: {space}(°{_data["t_max"]})🔺 (°{_data["t_min"]})🔹\n"
            
                await edit_message(data={
                    "chat_id": callback.chat_id,
                    "message_id": callback.message_id,
                    "text": text,
                    "parse_mode": "HTML",
                    "reply_markup":
                    {
                        "inline_keyboard":
                        [
                            [
                                {"text": "زمان آخرین آپدیت", "callback_data": "up_time_maxmin", "style": "primary"}
                            ],
                            [
                                {"text": "بازگشت", "callback_data": "back_3", "style": "danger"}
                            ]
                        ]
                    }
                })
            case t if "satellite" in t:
                try:
                    j = t[10:]
                    now:datetime = datetime.datetime.now() + timedelta(hours=7)
                    jnow:datetime = jdatetime.datetime.now()
                    img = None
                    caption = [[],[]]

                    await telegram_request("sendChatAction", {
                        "chat_id": callback.chat_id,
                        "action": "upload_photo"
                    })

                    match j:
                        case "lighting":
                            caption[1] = f"lighting_mazandaran_{now.year}{now.month}{now.day}{now.hour}{now.minute}"
                            
                            img = await satellite.do_lighting(now)
                            now2:datetime = img[1] + timedelta(hours=3,minutes=30)
                            now2 = now2.strftime("%H:%M")
                            caption[0] = f"🛰 رادار رعد و برق فعلی - مازندران\n🗓 آپدیت : {now2} {jnow.year}/{jnow.month}/{jnow.day}\n@mazmet_bot"
                        case "HD-15":
                            times = [
                                {"b_time": [0,15], "r_time": "00"},
                                {"b_time": [15,30], "r_time": "15"},
                                {"b_time": [30,45], "r_time": "30"},
                                {"b_time": [45,60], "r_time": "45"}
                            ]
                            caption[1] = f"satellite_mazandaran_{now.year}{now.month}{now.day}{now.hour}{now.minute}"
                            img = await satellite.do_satellit("HD-15", times, True, now, 16)
                            now2:datetime = img[1] + timedelta(hours=3,minutes=30)
                            now2 = now2.strftime("%H:%M")
                            caption[0] = f"🛰 ماهواره HD فعلی - مازندران\n🗓 آپدیت : {now2} {jnow.year}/{jnow.month}/{jnow.day}\n@mazmet_bot"
                        case "CT-15":
                            times = [
                                {"b_time": [0,15], "r_time": "00"},
                                {"b_time": [15,30], "r_time": "15"},
                                {"b_time": [30,45], "r_time": "30"},
                                {"b_time": [45,60], "r_time": "45"}
                            ]
                            caption[1] = f"satellite_mazandaran_{now.year}{now.month}{now.day}{now.hour}{now.minute}"
                            img = await satellite.do_satellit("CT-15", times, True, now, 16)
                            now2:datetime = img[1] + timedelta(hours=3,minutes=30)
                            now2 = now2.strftime("%H:%M")
                            caption[0] = f"🛰 ماهواره قله ابر فعلی - مازندران\n🗓 آپدیت : {now2} {jnow.year}/{jnow.month}/{jnow.day}\n@mazmet_bot"
                        case "CR-10":
                            times = [
                                {"b_time": [0,5], "r_time": "00"},
                                {"b_time": [5,10], "r_time": "05"},
                                {"b_time": [15,20], "r_time": "10"},
                                {"b_time": [20,25], "r_time": "15"},
                                {"b_time": [25,30], "r_time": "20"},
                                {"b_time": [30,35], "r_time": "25"},
                                {"b_time": [35,40], "r_time": "35"},
                                {"b_time": [40,45], "r_time": "40"},
                                {"b_time": [45,50], "r_time": "45"},
                                {"b_time": [55,59], "r_time": "50"}
                            ]

                            caption[1] = f"satellite_mazandaran_{now.year}{now.month}{now.day}{now.hour}{now.minute}"
                            img = await satellite.do_satellit("CR-10", times, True, now, 6)
                            now2:datetime = img[1] + timedelta(hours=3,minutes=30)
                            now2 = now2.strftime("%H:%M")
                            caption[0] = f"🛰 ماهواره رنگی فعلی - مازندران\n🗓 آپدیت : {now2} {jnow.year}/{jnow.month}/{jnow.day}\n@mazmet_bot"
                            
                        case "NT-10":
                            times = [
                                {"b_time": [0,5], "r_time": "00"},
                                {"b_time": [5,10], "r_time": "05"},
                                {"b_time": [15,20], "r_time": "10"},
                                {"b_time": [20,25], "r_time": "15"},
                                {"b_time": [25,30], "r_time": "20"},
                                {"b_time": [30,35], "r_time": "25"},
                                {"b_time": [35,40], "r_time": "35"},
                                {"b_time": [40,45], "r_time": "40"},
                                {"b_time": [45,50], "r_time": "45"},
                                {"b_time": [55,59], "r_time": "50"}
                            ]
                            caption[1] = f"satellite_mazandaran_{now.year}{now.month}{now.day}{now.hour}{now.minute}"
                            img = await satellite.do_satellit("NT-10", times, True, now, 6)
                            now2:datetime = img[1] + timedelta(hours=3,minutes=30)
                            now2 = now2.strftime("%H:%M")
                            caption[0] = f"🛰 ماهواره طبیعی فعلی - مازندران\n🗓 آپدیت : {now2} {jnow.year}/{jnow.month}/{jnow.day}\n@mazmet_bot"

                        case "FG-15":
                            times = [
                                {"b_time": [0,15], "r_time": "00"},
                                {"b_time": [15,30], "r_time": "15"},
                                {"b_time": [30,45], "r_time": "30"},
                                {"b_time": [45,60], "r_time": "45"}
                            ]
                            caption[1] = f"satellite_mazandaran_{now.year}{now.month}{now.day}{now.hour}{now.minute}"
                            img = await satellite.do_satellit("FG-15", times, True, now, 16)
                            now2:datetime = img[1] + timedelta(hours=3,minutes=30)
                            now2 = now2.strftime("%H:%M")
                            caption[0] = f"🛰 ماهواره مه فعلی - مازندران\n🗓 آپدیت : {now2} {jnow.year}/{jnow.month}/{jnow.day}\n@mazmet_bot"

                    if img[0] != None:
                        buffer = BytesIO()
                        img[0].save(buffer, format="PNG")
                        buffer.seek(0)

                        keyboard = [
                            [
                                {"text": "⚡️ رادار رعد و برق", "callback_data": "satellite_lighting", "style": "primary"},
                                {"text": "🛰 ماهواره HD", "callback_data": "satellite_HD-15", "style": "primary"},
                            ],
                            [   
                                {"text": "ماهواره رنگی (ویژه روز)", "callback_data": "satellite_CR-10", "style": "primary"},
                                {"text": "ماهواره طبیعی (شب و روز)", "callback_data": "satellite_NT-10", "style": "primary"},
                            ],
                            [
                                {"text": "ماهواره قله ابر", "callback_data": "satellite_CT-15", "style": "primary"},
                                {"text": "ماهواره مه", "callback_data": "satellite_FG-15", "style": "primary"}
                            ]
                        ]

                        await telegram_request("editMessageMedia", 
                            data={
                                "chat_id": callback.chat_id,
                                "message_id": callback.message_id,
                                "media": json.dumps({
                                    "type": "photo",
                                    "media": "attach://photo",
                                    "caption": caption[0]
                                }),
                                "reply_markup":
                                json.dumps({
                                    "inline_keyboard": keyboard
                                })
                            },
                            files={
                                "photo": (f"{caption[1]}.png", buffer, "image/png")
                            }       
                        )
                except Exception as e:
                    print(e)
                    return e
            case "back_3":
                await edit_message(data={
                    "chat_id": callback.chat_id,
                    "message_id": callback.message_id,
                    "text": (
                        "گزینه مورد نظر را انتخاب کنید"
                    ),
                    "reply_markup":
                    {
                        "inline_keyboard": 
                        [
                            [
                                {"text": "📊 جدول دمای فعلی", "callback_data": "temp_pic", "style": "success"},
                            ],
                            [
                                {"text": "🌡 دمای فعلی", "callback_data": "now_temp", "style": "success"},
                                {"text": "🔺🔻 کمینه و بیشینه", "callback_data": "maxmin_temp", "style": "success"},
                            ]   
                        ]
                    }
                })
            case "back_2":
                await edit_message(data={
                    "chat_id": callback.chat_id,
                    "message_id": callback.message_id,
                    "text": (
                        "گزینه مورد نظر را انتخاب کنید"
                    ),
                    "reply_markup":
                    {
                        "inline_keyboard": 
                        [
                            # [
                            #     {"text": "آمار کل", "callback_data": "rain", "style": "success"}   
                            # ],
                            [
                                {"text": "📊 نمودار مقایسه بارش", "callback_data": "rain_chart", "style": "success"}   
                            ],
                            [
                                {"text": "🌧 بارش 24 ساعته", "callback_data": "24_rain", "style": "success"},
                                {"text": "🌦 بارش 6 ساعته", "callback_data": "6_rain", "style": "success"}
                            ]
                        ],
                    }
                })
            case "back_1":
                await send_message_data(data={
                    "chat_id": callback.chat_id,
                    "text": (
                        f"سلام <b>{callback.user.first_name}</b> به ربات هواشناسی مازندران خوش آمدید\n"
                        "از منوی زیر میتونید برای دریافت خدمات استفاده کنید"
                    ),
                    "parse_mode": "HTML",
                    "reply_markup": {
                        "inline_keyboard": 
                        [
                            [
                                {"text": "حساب کاربری", "callback_data": "account", "style": "success"}
                            ]
                        ],
                        "keyboard":
                        [
                            [
                                {"text": "🌀 وضعیت فعلی مازندران"},
                            ],                            
                            [
                                {"text": "🌧 آمار بارش"},
                                {"text": "🌡 آمار دما"},
                            ],
                            [
                                {"text": "🛰 تصاویر ماهواره ای"},
                                {"text": "📊 ایستگاه ها"},
                            ],
                            [
                                {"text": "🗺 نقشه های پیش بینی"},
                                {"text": "🗓 پیش بینی آب و هوا"}
                            ]
                        ],
                        "resize_keyboard": True
                    }
                })

        await telegram_request("answerCallbackQuery", {"callback_query_id": callback.id})
        return {"ok": True}

        
    if msg.text == "/start":
        await send_message_data(data={
            "chat_id": msg.chat_id,
            "text": (
                f"سلام <b>{msg.user.first_name}</b> به ربات هواشناسی مازندران خوش آمدید\n"
                "از منوی زیر میتونید برای دریافت خدمات استفاده کنید"
            ),
            "parse_mode": "HTML",
            "reply_markup": {
                "inline_keyboard": 
                [
                    [
                        {"text": "حساب کاربری", "callback_data": "account", "style": "success"}
                    ]
                ],
                "keyboard":
                [
                    [
                        {"text": "🌀 وضعیت فعلی مازندران"},
                    ],
                    [
                        {"text": "🌧 آمار بارش"},
                        {"text": "🌡 آمار دما"},
                    ],
                    [
                        {"text": "🛰 تصاویر ماهواره ای"},
                        {"text": "📊 ایستگاه ها"},
                    ],
                    [
                        {"text": "🗺 نقشه های پیش بینی"},
                        {"text": "🗓 پیش بینی آب و هوا"}
                    ]
                ],
                "resize_keyboard": True
            }
        })

        await sql.input(f"""
                INSERT INTO users (first_name, last_name, user_id, username, date, chat_id)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id)
                DO UPDATE SET
                    username = excluded.username;
                """, (msg.user.first_name, msg.user.last_name, msg.user.id, msg.user.username, (jdatetime.datetime.now()+timedelta(hours=3, minutes=30)).strftime("%Y/%m/%d %H:%M"), msg.chat_id))
        
        return

    if "/a " in msg.text:
        if msg.user.id == 5859474607:
            text = msg.text[3:]
            users = await sql.output("SELECT chat_id FROM users")
            for i in users:
                id = int(str(i).replace(",","").replace("(","").replace(")",""))
                await send_message(id, text)
    elif "/af" in msg.text:
        if msg.user.id == 5859474607:
            src_msg_id = message.get("reply_to_message", {}).get("message_id", 0)
            users = await sql.output("SELECT chat_id FROM users")
            if src_msg_id != 0:
                for i in users:
                    id = int(str(i).replace(",","").replace("(","").replace(")",""))
                    await telegram_request("copyMessage",{
                        "chat_id": id,
                        "from_chat_id": msg.chat_id,
                        "message_id": src_msg_id,
                    })
            else:
                await send_reply(msg.chat_id, msg.message_id,"اول روی یه پیام ریپلای کن")


    match msg.text:
        case f if "آمار بارش" in f:
            await send_message_data(data={
                "chat_id": msg.chat_id,
                "text": (
                    "گزینه مورد نظر را انتخاب کنید"
                ),
                "reply_markup":
                {
                    "inline_keyboard": 
                    [
                        # [
                        #    {"text": "آمار کل", "callback_data": "rain_stats", "style": "success"}   
                        # ],
                        [
                           {"text": "📊 نمودار مقایسه بارش", "callback_data": "rain_chart", "style": "success"}   
                        ],
                        [
                            {"text": "🌧 بارش 48 ساعته", "callback_data": "48__rain", "style": "success"},
                            {"text": "🌧 بارش 24 ساعته", "callback_data": "24_rain", "style": "success"},
                            {"text": "🌦 بارش 6 ساعته", "callback_data": "6_rain", "style": "success"},
                        ]   
                    ],
                }
            })
        case f if "آمار دما" in f:
            await send_message_data(data={
                "chat_id": msg.chat_id,
                "text": (
                    "گزینه مورد نظر را انتخاب کنید"
                ),
                "reply_markup":
                {
                    "inline_keyboard": 
                    [
                        [
                            {"text": "📊 جدول دمای فعلی", "callback_data": "temp_pic", "style": "success"},
                        ],
                        [
                            {"text": "📊 دمای فعلی", "callback_data": "now_temp", "style": "success"},
                            {"text": "🔺🔻 کمینه و بیشینه", "callback_data": "maxmin_temp", "style": "success"},
                        ]
                    ]
                }
            })
        case f if "ایستگاه ها" in f:
            _stations = [
                {"name": "ساری", "id": 40759},
                {"name": "دشت ناز", "id": 40788},
                {"name": "قراخیل", "id": 40737},
                {"name": "آمل", "id": 99309},
                {"name": "امام زاده عبدلله", "id": 18468},
                {"name": "لائی", "id": 18426},
                {"name": "بابلسر", "id": 40736},
                {"name": "ایزدشهر", "id": 99308},
                {"name": "بندر امیراباد", "id": 99306},
                {"name": "جویبار", "id": 18377},
                {"name": "تنکابن", "id": 18332},
                {"name": "گلوگاه", "id": 99299},
                {"name": "رامسر", "id": 40732},
                {"name": "نوشهر", "id": 40734},
                {"name": "شیاده", "id": 18488},
                {"name": "پل سفید", "id": 99360},
                {"name": "آلاشت", "id": 99361},
                {"name": "کجور", "id": 99348},
                {"name": "کیاسر", "id": 40760},
                {"name": "کلاردشت", "id": 18410},
                {"name": "سیاه بیشه", "id": 40735},
                {"name": "بلده", "id": 99357},
                {"name": "بیشه بنه", "id": 18389},
                {"name": "دلیر", "id": 18423},
                {"name": "رینه", "id": 99340}
            ]
            keyboard = [[{"text": "📊 همه ایستگاه ها", "callback_data": "none"}],[]]
            _i = 1
            for i in _stations:
                if len(keyboard[_i]) <= 3: 
                    keyboard[_i].append({"text": i["name"], "callback_data": f"station_{i["id"]}"})
                    if len(keyboard[_i]) == 3:
                        _i += 1
                        keyboard.append([])

            await send_message_data(data={
                "chat_id": msg.chat_id,
                "text": (
                    "ایستگاه مورد نظر را انتخاب کنید:"
                ),
                "reply_markup":
                {
                    "inline_keyboard": keyboard
                }
            })
        case f if "تصاویر ماهواره ای" in f:
            keyboard = [
                [
                    {"text": "⚡️ رادار رعد و برق", "callback_data": "satellite_lighting", "style": "primary"},
                    {"text": "🛰 ماهواره HD", "callback_data": "satellite_HD-15", "style": "primary"},
                ],
                [   
                    {"text": "ماهواره رنگی (ویژه روز)", "callback_data": "satellite_CR-10", "style": "primary"},
                    {"text": "ماهواره طبیعی (شب و روز)", "callback_data": "satellite_NT-10", "style": "primary"},
                ],
                [
                    {"text": "ماهواره قله ابر", "callback_data": "satellite_CT-15", "style": "primary"},
                    {"text": "ماهواره مه", "callback_data": "satellite_FG-15", "style": "primary"}
                ]
            ]

            with open(os.path.join(BASE_DIR, "templates", "logo.jpg"), "rb") as photo:
                await telegram_request("sendPhoto", 
                    data={
                        "chat_id": msg.chat_id, 
                        "reply_to_message_id": msg.message_id,
                        "caption": "گزینه مورد نظر را انتخاب کنید",
                        "reply_markup":
                        json.dumps({
                            "inline_keyboard": keyboard
                        })
                    },
                    files={
                        "photo": ("logo.jpg", photo, "image/jpg")
                    }                     
                )

        case f if "نقشه های پیش بینی" in f:
            keyboard = [
                {"text": "بارش", "callback_data": "fmap_rain", "style": "primary"},
                {"text": "برف", "callback_data": "fmap_snow", "style": "primary"},
                {"text": "دما", "callback_data": "fmap_temp", "style": "primary"},
                {"text": "باد", "callback_data": "fmap_wind", "style": "primary"},
                {"text": "فشار", "callback_data": "fmap_pressure", "style": "primary"},
            ]

            await send_message_data(data={
                "chat_id": msg.chat_id,
                "text": (
                    "گزینه مورد نظر را انتخاب کنید:"
                ),
                "reply_markup":
                {
                    "inline_keyboard": keyboard
                }
            })
        case "🌀 وضعیت فعلی مازندران":

            res = await send_message(msg.chat_id, "♻️ درحال تهیه نقشه وضعیت فعلی ایستگاه های مازندران...")
            img = await st.do_nowweather()
            buffer = BytesIO()
            img[0].save(buffer, format="PNG")
            buffer.seek(0)

            await telegram_request("deleteMessage", {
                "chat_id": res.get("result",{}).get("chat",{}).get("id",0),
                "message_id": res.get("result",{}).get("message_id",{})
            })

            await telegram_request("sendPhoto", 
                data={"chat_id": msg.chat_id, "reply_to_message_id": msg.message_id,
                    "parse_mode": "HTML",
                    "caption": f"وضعیت فعلی ایستگاه های مازندران\n🗓 آپدیت: {img[1]}\n\n@mazmet_bot - ربات هواشناسی مازندران"
                },
                files={
                    "photo": ("report.png", buffer, "image/png")
                }     
            )
    # match status:
    #     case "main":
    #         pass
    #     case "enter_bot_name_1":
    #        pass
    #     case text if "enter_bot_token_1" in text:
    #        pass

    return {"ok": True}
