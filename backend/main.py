from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import Base, engine
from routes import users

Base.metadata.create_all(bind=engine)
app = FastAPI()

app.include_router(users.router, prefix='/api/users', tags=['users'])

origin = [
    # add URL's
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origin,
    allow_credentials=True,
    allow_headers=['*'],
    allow_methods=['*']
)
