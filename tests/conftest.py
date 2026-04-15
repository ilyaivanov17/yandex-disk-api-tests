import pytest
import logging
from api import YandexDiskClient
from utils import setup_logger, generate_random_string, create_temp_file

setup_logger(level=logging.INFO)

@pytest.fixture(scope="session")
def client():
    return YandexDiskClient()

@pytest.fixture
def test_folder(client):
    folder_name = f"autotest_{generate_random_string(10)}"
    client.create_folder(folder_name)
    yield folder_name
    try:
        client.delete_resource(folder_name)
    except Exception as e:
        logging.warning(f"Не удалось удалить папку {folder_name}: {e}")

@pytest.fixture
def test_file(client, test_folder):
    local_file = create_temp_file(content=f"test content {generate_random_string()}")
    remote_path = f"{test_folder}/test_file_{generate_random_string()}.txt"
    client.upload_file(local_file, remote_path)
    yield remote_path