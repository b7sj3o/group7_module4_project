from fastapi import FastAPI

from app.api import sources, keywords, news, tasks, generate, posts


app = FastAPI()

app.include_router(sources.router)
app.include_router(keywords.router)
app.include_router(news.router)
app.include_router(tasks.router)
app.include_router(generate.router)
app.include_router(posts.router)

@app.get("/api/health")
async def health():
    return {"status": "ok"}

