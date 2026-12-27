import os


def data_dir():
    return os.environ.get("APP_DATA_DIR", "data")
