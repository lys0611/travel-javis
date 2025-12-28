import os
import sys
from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
# from myapp import mymodel
# target_metadata = mymodel.Base.metadata

# 프로젝트 루트 디렉토리를 sys.path에 추가하여 app 모듈을 임포트할 수 있도록 함
# traveljavis-project/javis_back/alembic/env.py -> traveljavis-project/javis_back -> traveljavis-project
# 따라서 parents[2]는 traveljavis-project 디렉토리
# parents[1]은 javis_back 디렉토리
# app 디렉토리를 sys.path에 추가하여 app.models와 app.core.config를 임포트할 수 있도록 함
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))) # javis_back 디렉토리
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'app'))) # app 디렉토리

from app.models import Base # app/models.py에서 Base 임포트
from app.core.config import settings # app.core.config에서 settings 인스턴스 임포트

target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired here.
# my_url = config.get_main_option("sqlalchemy.url") # alembic.ini에서 가져오는 경우

def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    # db_url = config.get_main_option("sqlalchemy.url") # alembic.ini에서 가져오는 경우
    # 또는 직접 설정
    db_url = settings.SQLALCHEMY_DATABASE_URI # settings.SQLALCHEMY_DATABASE_URI 사용

    # 비동기 드라이버를 동기 드라이버로 임시 변경 (오프라인 모드에서도 필요할 수 있음)
    if db_url.startswith("mysql+asyncmy://"):
        db_url = db_url.replace("mysql+asyncmy://", "mysql+mysqlconnector://")
    elif db_url.startswith("mysql+aiomysql://"):
        db_url = db_url.replace("mysql+aiomysql://", "mysql+pymysql://")

    context.configure(
        url=db_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    # connectable = engine_from_config(
    #     config.get_section(config.config_ini_section, {}),
    #     prefix="sqlalchemy.",
    #     poolclass=pool.NullPool,
    # )

    # 프로젝트 설정에서 데이터베이스 URL 가져오기
    db_url = settings.SQLALCHEMY_DATABASE_URI # settings.SQLALCHEMY_DATABASE_URI 사용

    # 비동기 드라이버를 동기 드라이버로 임시 변경
    if db_url.startswith("mysql+asyncmy://"):
        db_url = db_url.replace("mysql+asyncmy://", "mysql+mysqlconnector://")
    elif db_url.startswith("mysql+aiomysql://"):
        db_url = db_url.replace("mysql+aiomysql://", "mysql+pymysql://")

    connectable = engine_from_config(
        {"sqlalchemy.url": db_url}, # 여기에 데이터베이스 URL을 직접 전달
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            # render_as_batch=True, # SQLite 사용 시 필요할 수 있음
            # include_object=include_object, # 특정 객체만 포함할 경우
            # process_revision_directives=process_revision_directives, # 리비전 지시문 처리
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
