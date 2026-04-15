import time
from utils import generate_random_string, create_temp_file

def test_clear_trash(client, test_folder):
    remote = f"{test_folder}/clear_trash_{generate_random_string()}.txt"
    local = create_temp_file("clear")
    client.upload_file(local, remote)
    client.delete_resource(remote, permanently=False)
    time.sleep(2)
    client.clear_trash()
    time.sleep(5)
    trash = client.get_trash_contents()
    items = trash.get("_embedded", {}).get("items", [])
    our_files = [item for item in items if test_folder in item.get("origin_path", "")]
    assert len(our_files) == 0
