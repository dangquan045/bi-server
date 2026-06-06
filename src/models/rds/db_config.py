import logging
import os
# import pymysql
from typing import Optional, Any
from urllib import parse
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .retry_query import RetryingQuery

from src.utils.enviroment import DATABASE_NAME, DATABASE_USER, DATABASE_PASSWORD, DATABASE_HOST, DATABASE_PORT

password = DATABASE_PASSWORD.replace('"', '')
# mysql_password = MYSQL_DATABASE_PASSWORD.replace('"', '')
db_server_uri = f'postgresql://{DATABASE_USER}:{password}@{DATABASE_HOST}:{DATABASE_PORT}/{DATABASE_NAME}'
# mysql_url = f'mysql+mysqlconnector://{MYSQL_DATABASE_USER}:{mysql_password}@{MYSQL_DATABASE_HOST}:{MYSQL_DATABASE_PORT}/{MYSQL_DATABASE_NAME}'

engine = create_engine(db_server_uri, pool_size=10, max_overflow=2,
                       pool_recycle=300, pool_pre_ping=True, pool_use_lifo=True, echo=True)
# mysql_engine = create_engine(mysql_url)

SessionLocal = sessionmaker(bind=engine, class_=RetryingQuery,
                            autoflush=True, autocommit=True, expire_on_commit=False)
# SessionMySQL = sessionmaker(bind=mysql_engine)

# Dependency


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
