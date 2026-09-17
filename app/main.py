import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from app.database import Base, engine, SessionLocal
from app.models import TimeRecord

KYIV_TZ = ZoneInfo('Europe/Kyiv')
templates = Jinja2Templates(directory="app/templates")

def save_time_record():
    db = SessionLocal()
    try:
        now_utc = datetime.now(timezone.utc)
        now_local = now_utc.astimezone(KYIV_TZ)

        record = TimeRecord(
            timezone ="Europe/Kyiv",
            local_time = now_local.replace(tzinfo=None),
            utc_time = now_utc.replace(tzinfo=None),
            weekday = now_local.strftime("%A"),
            unix_timestamp = int(now_utc.timestamp()),
        )
        db.add(record)
        db.commit()

        print(f"Saved: {now_local}")

    finally:
        db.close()

async def time_worker():
    while True:
        save_time_record()
        await asyncio.sleep(180)

@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(time_worker())

    yield

    task.cancel()    


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="chronoPulse",
    version="1.0.0",
    lifespan=lifespan,
)

@app.get("/")
async def root(request: Request):
    db = SessionLocal()
    try:
        records = (
            db.query(TimeRecord)
            .order_by(TimeRecord.id.desc())
            .limit(10)
            .all()
        )
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context = {
                "records" : records
            },
        )
    finally:
        db.close()


@app.get('/health')
async def health():
    return {
        'status': 'healthy'
    }

@app.get('/records')
async def get_records():
    db = SessionLocal()
    try:
        records = db.query(TimeRecord).order_by(TimeRecord.id.desc()).limit(20).all()
        return records
    finally:
        db.close()