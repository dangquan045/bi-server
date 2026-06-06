# Backend VN Website

## Install packages
This project using Poetry(https://python-poetry.org/) as package manager. You will need to install Poetry on your machine and run following commands at project root directory

```shell
poetry shell
poetry install
```

## Start Development Server

- Install redis locally
- Install postgres locallly
- Run commands

```bash
source ./run_api.bash
```

## Migration
- New migrate
```shell
alembic revision -m "create_table_zoho_pmblog_module"
```
or
```bash
alembic revision --autogenerate -m "create_table_zoho_pmblog_module"
```

- Run migration
alembic upgrade head