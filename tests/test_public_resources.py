import pytest

def test_get_public_info(client, test_file):
    url = client.publish_resource(test_file)
    if url is None:
        pytest.skip("Публикация не поддерживается для данного аккаунта")
    public_key = url.split("/")[-1] if "/" in url else url
    info = client.get_public_resource_info(public_key)
    assert info["type"] == "file"
    client.unpublish_resource(test_file)

def test_save_public_to_disk(client, test_file):
    url = client.publish_resource(test_file)
    if url is None:
        pytest.skip("Публикация не поддерживается для данного аккаунта")
    public_key = url.split("/")[-1] if "/" in url else url
    result = client.save_public_resource_to_disk(public_key)
    assert "operation_id" in result or "href" in result
    client.unpublish_resource(test_file)