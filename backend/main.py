from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from database import Base, engine
from routes import users, content, characters

Base.metadata.create_all(bind=engine)
app = FastAPI()

app.include_router(users.router, prefix='/api/users', tags=['users'])
app.include_router(content.router, prefix='/api/content', tags=['Content'])
app.include_router(characters.router, prefix='/api/charaters', tags=['Charaters'])

app.mount('/static', StaticFiles(directory="static"), name='static')
app.mount('/media', StaticFiles(directory='media'), name='media')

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
