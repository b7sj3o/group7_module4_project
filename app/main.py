from fastapi import Depends, FastAPI

from app.api import secured_route_modules, open_route_modules 
from app.auth import get_current_admin


app = FastAPI()

for module in open_route_modules:
    app.include_router(module.router)
    
for module in secured_route_modules:
    app.include_router(module.router, dependencies=[Depends(get_current_admin)])

@app.get("/api/health")
async def health():
    return {"status": "ok"}
