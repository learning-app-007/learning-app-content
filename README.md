# Learning app microservice for content with lessons

Content API for Explore. A lesson has a title, an optional list of tags, and at least a link or an explanation.

From `learning-app`, run `docker compose up -d --build content` and open `http://localhost:8001/docs`.
`main.py` defines the API routes. `data.py` holds the models, three examples, and SQLite storage. The database file is created on startup.
