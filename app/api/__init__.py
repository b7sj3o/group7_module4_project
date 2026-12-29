from . import auth, generate, keywords, logs, news, posts, sources, tasks


secured_route_modules = (
    generate,
    keywords,
    logs,
    news,
    posts,
    sources,
    tasks
)
open_route_modules = (
    auth,
)