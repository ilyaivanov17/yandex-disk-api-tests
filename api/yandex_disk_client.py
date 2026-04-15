import requests
import logging
import time
from typing import Optional, Dict, Any
from uritemplate import expand

from config.settings import settings
from api.exceptions import (
    YandexDiskAPIError,
    ResourceNotFoundError,
    AuthorizationError,
    UploadError
)

logger = logging.getLogger(__name__)


class YandexDiskClient:
    """Клиент для REST API Яндекс.Диска."""

    def __init__(self, token: Optional[str] = None):
        self.base_url = settings.BASE_URL
        self.token = token or settings.OAUTH_TOKEN
        self.headers = {
            "Authorization": f"OAuth {self.token}",
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
        self.timeout = settings.REQUEST_TIMEOUT
        self.session = requests.Session()
        self.session.headers.update(self.headers)

    def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict] = None,
        data: Optional[Any] = None,
        json: Optional[Dict] = None,
        headers: Optional[Dict] = None,
        expected_status: Optional[int] = None,
    ) -> requests.Response:
        url = f"{self.base_url}{endpoint}"
        req_headers = self.headers.copy()
        if headers:
            req_headers.update(headers)

        logger.debug(f"Request: {method} {url} | Params: {params}")

        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                data=data,
                json=json,
                headers=req_headers,
                timeout=self.timeout
            )
            logger.debug(f"Response: {response.status_code} | Body: {response.text[:200]}")

            if expected_status and response.status_code != expected_status:
                self._handle_error_response(response)
            if response.status_code >= 400:
                self._handle_error_response(response)

            return response
        except requests.exceptions.RequestException as e:
            logger.error(f"Сетевая ошибка: {e}")
            raise YandexDiskAPIError(f"Ошибка соединения: {e}") from e

    def _handle_error_response(self, response: requests.Response):
        try:
            error_data = response.json()
            message = error_data.get("message", response.text)
        except ValueError:
            message = response.text

        if response.status_code == 401:
            raise AuthorizationError(f"Ошибка авторизации: {message}")
        elif response.status_code == 404:
            raise ResourceNotFoundError(f"Ресурс не найден: {message}")
        else:
            raise YandexDiskAPIError(f"API Error {response.status_code}: {message}")

    def _wait_for_operation(self, operation_id: str, timeout_sec: int = 30) -> Dict:
        start = time.time()
        while True:
            status = self.get_operation_status(operation_id)
            if status.get("status") == "success":
                return status
            if status.get("status") == "failed":
                raise YandexDiskAPIError(f"Операция {operation_id} завершилась ошибкой")
            if time.time() - start > timeout_sec:
                raise TimeoutError(f"Операция {operation_id} не завершилась за {timeout_sec}с")
            time.sleep(1)

    # ---------- Основные методы ----------
    def get_disk_info(self) -> Dict:
        response = self._make_request("GET", "", expected_status=200)
        return response.json()

    def get_resource_info(self, path: str, fields: Optional[str] = None) -> Dict:
        params = {"path": path}
        if fields:
            params["fields"] = fields
        response = self._make_request("GET", "/resources", params=params, expected_status=200)
        return response.json()

    def create_folder(self, path: str) -> Dict:
        params = {"path": path}
        response = self._make_request("PUT", "/resources", params=params)
        if response.status_code not in (201, 409):
            self._handle_error_response(response)
        return response.json() if response.content else {}

    def delete_resource(self, path: str, permanently: bool = False) -> None:
        params = {"path": path, "permanently": str(permanently).lower()}
        response = self._make_request("DELETE", "/resources", params=params)
        if response.status_code not in (202, 204):
            self._handle_error_response(response)

    def copy_resource(self, from_path: str, to_path: str, overwrite: bool = False) -> Dict:
        params = {"from": from_path, "path": to_path, "overwrite": str(overwrite).lower()}
        response = self._make_request("POST", "/resources/copy", params=params)
        if response.status_code == 202:
            op_id = response.json().get("operation_id")
            if op_id:
                return self._wait_for_operation(op_id)
        return response.json() if response.content else {}

    def move_resource(self, from_path: str, to_path: str, overwrite: bool = False) -> Dict:
        params = {"from": from_path, "path": to_path, "overwrite": str(overwrite).lower()}
        response = self._make_request("POST", "/resources/move", params=params)
        if response.status_code == 202:
            op_id = response.json().get("operation_id")
            if op_id:
                return self._wait_for_operation(op_id)
        return response.json() if response.content else {}

    def get_files_list(self, limit: int = 20, offset: int = 0, sort: str = "name") -> Dict:
        params = {"limit": limit, "offset": offset, "sort": sort}
        response = self._make_request("GET", "/resources/files", params=params, expected_status=200)
        return response.json()

    def get_last_uploaded(self, limit: int = 20) -> Dict:
        params = {"limit": limit}
        response = self._make_request("GET", "/resources/last-uploaded", params=params, expected_status=200)
        return response.json()

    def get_upload_link(self, path: str, overwrite: bool = False) -> str:
        params = {"path": path, "overwrite": str(overwrite).lower()}
        response = self._make_request("GET", "/resources/upload", params=params, expected_status=200)
        return response.json()["href"]

    def upload_file(self, local_path: str, remote_path: str, overwrite: bool = False) -> None:
        try:
            upload_url = self.get_upload_link(remote_path, overwrite)
        except YandexDiskAPIError as e:
            raise UploadError(f"Не удалось получить ссылку для загрузки: {e}") from e

        try:
            with open(local_path, "rb") as f:
                upload_response = requests.put(upload_url, data=f, timeout=self.timeout)
                if upload_response.status_code not in (201, 202):
                    raise UploadError(f"Ошибка загрузки: {upload_response.status_code}")
                logger.info(f"Файл {local_path} загружен как {remote_path}")
        except (IOError, requests.RequestException) as e:
            raise UploadError(f"Ошибка при загрузке: {e}") from e

    def get_download_link(self, path: str) -> str:
        params = {"path": path}
        response = self._make_request("GET", "/resources/download", params=params, expected_status=200)
        return response.json()["href"]

    def download_file(self, remote_path: str, local_path: str) -> None:
        download_url = self.get_download_link(remote_path)
        response = requests.get(download_url, stream=True, timeout=self.timeout)
        if response.status_code == 200:
            with open(local_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            logger.info(f"Файл {remote_path} скачан в {local_path}")
        else:
            raise YandexDiskAPIError(f"Ошибка скачивания: {response.status_code}")

    def publish_resource(self, path: str) -> str:
        params = {"path": path}
        response = self._make_request("PUT", "/resources/publish", params=params, expected_status=200)
        data = response.json()
        public_url = data.get("public_url")
        if not public_url:
            public_key = data.get("public_key")
            if public_key:
                public_url = f"https://disk.yandex.ru/d/{public_key}"
        return public_url

    def unpublish_resource(self, path: str) -> None:
        params = {"path": path}
        response = self._make_request("PUT", "/resources/unpublish", params=params)
        if response.status_code not in (200, 204):
            self._handle_error_response(response)

    def resource_exists(self, path: str) -> bool:
        try:
            self.get_resource_info(path, fields="name")
            return True
        except ResourceNotFoundError:
            return False

    # ---------- Публичные ресурсы ----------
    def get_public_resource_info(self, public_key: str, path: Optional[str] = None) -> Dict:
        params = {"public_key": public_key}
        if path:
            params["path"] = path
        response = self._make_request("GET", "/public/resources", params=params, expected_status=200)
        return response.json()

    def get_public_download_link(self, public_key: str, path: Optional[str] = None) -> str:
        params = {"public_key": public_key}
        if path:
            params["path"] = path
        response = self._make_request("GET", "/public/resources/download", params=params, expected_status=200)
        return response.json()["href"]

    def save_public_resource_to_disk(self, public_key: str, name: Optional[str] = None, save_path: Optional[str] = None) -> Dict:
        params = {"public_key": public_key}
        if name:
            params["name"] = name
        if save_path:
            params["save_path"] = save_path
        response = self._make_request("POST", "/public/resources/save-to-disk", params=params)
        if response.status_code == 202:
            op_id = response.json().get("operation_id")
            if op_id:
                return self._wait_for_operation(op_id)
        return response.json() if response.content else {}

    # ---------- Корзина ----------
    def get_trash_contents(self, limit: int = 20, offset: int = 0) -> Dict:
        params = {"limit": limit, "offset": offset}
        response = self._make_request("GET", "/trash/resources", params=params, expected_status=200)
        return response.json()

    def restore_from_trash(self, path: str, name: Optional[str] = None, overwrite: bool = False) -> Dict:
        params = {"path": path, "overwrite": str(overwrite).lower()}
        if name:
            params["name"] = name
        response = self._make_request("PUT", "/trash/resources/restore", params=params)
        if response.status_code == 202:
            op_id = response.json().get("operation_id")
            if op_id:
                return self._wait_for_operation(op_id)
        return response.json() if response.content else {}

    def clear_trash(self) -> None:
        response = self._make_request("DELETE", "/trash/resources")
        if response.status_code not in (202, 204):
            self._handle_error_response(response)
        if response.status_code == 202:
            op_id = response.json().get("operation_id")
            if op_id:
                self._wait_for_operation(op_id)

    # ---------- Операции ----------
    def get_operation_status(self, operation_id: str) -> Dict:
        endpoint = f"/operations/{operation_id}"
        response = self._make_request("GET", endpoint, expected_status=200)
        return response.json()

    # ---------- Hypermedia ----------
    def follow_link(self, resource: Dict, link_name: str, params: Optional[Dict] = None) -> Dict:
        links = resource.get("_links")
        if not links or link_name not in links:
            raise YandexDiskAPIError(f"Ссылка '{link_name}' не найдена")

        link_info = links[link_name]
        method = link_info["method"]
        href_template = link_info["href"]
        if params:
            url = expand(href_template, params)
        else:
            url = href_template

        if url.startswith(self.base_url):
            endpoint = url[len(self.base_url):]
        else:
            endpoint = url

        response = self._make_request(method, endpoint, params=params)
        return response.json() if response.content else {}