from utils import generate_random_string, create_temp_file
import pytest

def test_get_disk_info(client):
    info = client.get_disk_info()
    assert "user" in info
    assert "total_space" in info

def test_create_folder(client):
    folder = f"test_folder_{generate_random_string()}"
    client.create_folder(folder)
    assert client.resource_exists(folder)
    client.delete_resource(folder)

def test_get_resource_info(client, test_folder):
    info = client.get_resource_info(test_folder)
    assert info["name"] == test_folder
    assert info["type"] == "dir"

def test_upload_file(client, test_folder):
    local = create_temp_file("Hello Yandex!")
    remote = f"{test_folder}/upload_{generate_random_string()}.txt"
    client.upload_file(local, remote)
    assert client.resource_exists(remote)

def test_download_file(client, test_file, tmp_path):
    local_path = tmp_path / "downloaded.txt"
    client.download_file(test_file, str(local_path))
    assert local_path.exists()

def test_publish_unpublish(client, test_file):
    result = client.publish_resource(test_file)
    if result is None:
        pytest.skip("Публикация не поддерживается для данного аккаунта")
    info = client.get_resource_info(test_file)
    assert "public_url" in info or "public_key" in info
    client.unpublish_resource(test_file)