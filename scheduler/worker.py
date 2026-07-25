from apscheduler.schedulers.blocking import BlockingScheduler
from backend.app.config import settings
from backend.app.main import sync

scheduler = BlockingScheduler(timezone="UTC")
scheduler.add_job(sync, "interval", minutes=settings.crawl_interval, id="hes-sync", replace_existing=True)

if __name__ == "__main__":
    sync(); scheduler.start()
