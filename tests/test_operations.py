from utils import generate_random_string

def test_copy_resource(client, test_file, test_folder):
    new_path = f"{test_folder}/copy_{generate_random_string()}.txt"
    client.copy_resource(test_file, new_path)
    assert client.resource_exists(new_path)

def test_move_resource(client, test_file, test_folder):
    new_path = f"{test_folder}/moved_{generate_random_string()}.txt"
    client.move_resource(test_file, new_path)
    assert not client.resource_exists(test_file)
    assert client.resource_exists(new_path)
    # Возвращаем обратно
    client.move_resource(new_path, test_file)

def test_operation_status(client, test_file, test_folder):
    new_path = f"{test_folder}/op_status_{generate_random_string()}.txt"
    resp = client._make_request("POST", "/resources/copy", params={"from": test_file, "path": new_path})
    if resp.status_code == 202:
        op_id = resp.json()["operation_id"]
        status = client.get_operation_status(op_id)
        assert status["status"] in ["success", "in-progress"]