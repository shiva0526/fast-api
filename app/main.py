from fastapi import FastAPI 
from fastapi.middleware.cors import CORSMiddleware

from.import models
from .config import settings
from.database import engine
# Create the database tables if they do not exist
# models.Base.metadata.create_all(bind=engine)

from .routers import post, user, auth,vote


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Allows all headers
)



# example format "request get method url:"/"

app.include_router(post.router)
app.include_router(user.router)
app.include_router(auth.router)
app.include_router(vote.router)

@app.get("/")  
# @->decorator    app->reference of fast api instance
# get->method      ("/")->path
async def root(): # root-> normal function
    return {"message": "Hi shiva"}




