# Imports--------------------------
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
import data
from data import Lesson, LessonInput, LessonSummary
# ---------------------------------


@asynccontextmanager
async def lifespan(_: FastAPI):
    data.init_db()
    yield
# ---------------------------------


app = FastAPI(title="Learning App - Content Service", lifespan=lifespan)

@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/content/lessons", response_model=list[LessonSummary])
def list_lessons() -> list[Lesson]:
    return data.list_lessons()


@app.get("/api/content/lessons/{slug}")
def get_lesson(slug: str) -> Lesson:
    lesson = data.get_lesson(slug)
    if lesson is None:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return lesson


@app.post("/api/content/lessons", status_code=201)
def create_lesson(lesson: LessonInput) -> Lesson:
    return data.create_lesson(lesson)
# ---------------------------------
