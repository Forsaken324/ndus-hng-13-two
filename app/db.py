from sqlmodel import create_engine
from dotenv import load_dotenv

import os

load_dotenv()

DATABASE_URL = os.getenv('DATABASE_URL')
print(DATABASE_URL)

if not DATABASE_URL:
    raise Exception('Database url string not found')

engine = create_engine(DATABASE_URL, echo=True)