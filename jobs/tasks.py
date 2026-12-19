from vercel.schedules import schedule
from main import update_data_schedule

@schedule(cron="*/15 * * * *", name="get-data")

async def get_data_schedule():
    print("getting weather data started")

    await update_data_schedule()

    print("get weather data finished")