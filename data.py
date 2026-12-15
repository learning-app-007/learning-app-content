# Imports--------------------------
import os
import sqlite3
from contextlib import closing

from uuid import uuid4
from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator, model_validator
# ---------------------------------


class LessonInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1)
    url: HttpUrl | None = None
    explanation: str | None = None
    tags: list[str] = Field(default_factory=list)

    @field_validator("tags")
    @classmethod
    def normalize_tags(cls, tags: list[str]) -> list[str]:
        normalized = (tag.strip().lstrip("#").strip().lower() for tag in tags)
        return list(dict.fromkeys(tag for tag in normalized if tag))

    @model_validator(mode="after")
    def require_content(self):
        if not (self.url or self.explanation):
            raise ValueError("Provide a link or an explanation")
        return self
# ---------------------------------


class Lesson(LessonInput):
    id: str


class LessonSummary(BaseModel):
    id: str
    title: str
    url: HttpUrl | None
    tags: list[str]


examples = {
    "python-basics": Lesson(
        id="python-basics",
        title="Python basics",
        url="https://docs.python.org/3/tutorial/introduction.html",
        explanation="Try storing your name in a variable and printing it before reading the examples.",
        tags=["programming", "python"],
    ),
    "http-basics": Lesson(
        id="http-basics",
        title="HTTP basics",
        url="https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Overview",
        tags=["programming", "web"],
    ),
    "learning-with-retrieval": Lesson(
        id="learning-with-retrieval",
        title="Practice active recall",
        explanation="Read a short section, put it aside, and write down what you remember. Compare your notes with the text.",
        tags=["study-skills"],
    ),
}
database_path = os.getenv("CONTENT_DATABASE", "db.sqlite3")
# ---------------------------------


def init_db() -> None: # all temporary, TODO: move to real database
    with closing(sqlite3.connect(database_path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS lessons (id TEXT PRIMARY KEY, data TEXT NOT NULL)")


def list_lessons() -> list[Lesson]:
    with closing(sqlite3.connect(database_path)) as db:
        rows = db.execute("SELECT data FROM lessons ORDER BY rowid").fetchall()
    return [*examples.values(), *(Lesson.model_validate_json(data) for (data,) in rows)]


def get_lesson(lesson_id: str) -> Lesson | None:
    if lesson_id in examples:
        return examples[lesson_id]
    with closing(sqlite3.connect(database_path)) as db:
        row = db.execute("SELECT data FROM lessons WHERE id = ?", (lesson_id,)).fetchone()
    return Lesson.model_validate_json(row[0]) if row else None


def create_lesson(data: LessonInput) -> Lesson:
    lesson = Lesson(id=uuid4().hex, **data.model_dump())
    with closing(sqlite3.connect(database_path)) as db, db:
        db.execute("INSERT INTO lessons (id, data) VALUES (?, ?)", (lesson.id, lesson.model_dump_json()))
    return lesson
# ---------------------------------
