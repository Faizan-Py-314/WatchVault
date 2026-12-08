from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy import create_engine

SQLALCHEMY_URL = 'sqlite:///./content.db'

engine = create_engine(SQLALCHEMY_URL, connect_args={'check_same_thread': False})

LocalSession = sessionmaker(autoflush=False, autocommit=False, bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    with LocalSession() as session:
        yield session

