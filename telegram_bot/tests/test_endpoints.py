import os
import runpy
import unittest
from shutil import copyfile
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace

from aiohttp import web
from aiohttp.test_utils import TestServer



def settings(env_text):
    with TemporaryDirectory() as folder, patch.dict(os.environ, {}, clear=True):
        path = Path(folder) / "config.py"
        copyfile(Path(__file__).parents[1] / "config.py", path)
        path.with_name(".env").write_text(env_text, encoding="utf-8")
        return SimpleNamespace(**runpy.run_path(str(path)))


class EndpointsTest(unittest.IsolatedAsyncioTestCase):
    def test_cloud_defaults(self):
        cfg = settings("")
        self.assertEqual(cfg.VKTEAMS_AUTH_BASE, "https://u.myteam.vmailru.net/api/v139/wim/auth")
        self.assertEqual(cfg.VKTEAMS_WEB_ORIGIN, "https://myteam.mail.ru")
        self.assertEqual(len(cfg.VKTEAMS_AVATAR_BASES), 2)

    def test_full_rapi_url(self):
        cfg = settings("VKTEAMS_API_BASE=https://teams.example.org/proxy/api/v150/rapi/")
        self.assertEqual(cfg.VKTEAMS_AUTH_BASE, "https://teams.example.org/proxy/api/v150/wim/auth")
        self.assertEqual(cfg.VKTEAMS_FILES_BASE, "https://teams.example.org/proxy/api/v150/files")
        self.assertEqual(cfg.VKTEAMS_WEB_ORIGIN, "https://teams.example.org")

    def test_custom_paths(self):
        cfg = settings("""VKTEAMS_API_BASE=https://api.example.org/proxy/api/v150/rapi/
VKTEAMS_WEB_ORIGIN=https://web.example.org/
VKTEAMS_FILES_BASE=https://files.example.org/files/
VKTEAMS_AUTH_BASE=https://login.example.org/wim/auth/""")
        self.assertEqual(cfg.VKTEAMS_API_BASE, "https://api.example.org/proxy/api/v150/rapi")
        self.assertEqual(cfg.VKTEAMS_WEB_ORIGIN, "https://web.example.org")
        self.assertEqual(cfg.VKTEAMS_AVATAR_BASES, ["https://files.example.org/files"])
        self.assertEqual(cfg.VKTEAMS_AUTH_BASE, "https://login.example.org/wim/auth")

    async def test_corporate_server(self):
        requests = []

        async def handler(request):
            requests.append((request.path, request.headers["Origin"], request.headers["Referer"]))
            if request.path.endswith("/avatar/get"):
                return web.Response(body=b"GIF89a" + bytes(60), content_type="image/gif")
            return web.json_response({
                "response": {"statusCode": 200, "data": {"token": {"a": "test"}, "aimsid": "test"}},
                "status": {"code": 20000}, "result": {"info": {"dlink": "test"}},
            })

        app = web.Application()
        app.router.add_route("*", "/{path:.*}", handler)
        async with TestServer(app) as server:
            origin = str(server.make_url("/")).rstrip("/")
            cfg = settings(f"VKTEAMS_API_BASE={origin}/")
            self.assertEqual(cfg.VKTEAMS_AVATAR_BASES, [origin + "/api/v139/files"])
            with patch.dict("sys.modules", {"config": cfg}):
                client = runpy.run_path(str(Path(__file__).parents[1] / "vkteams_client.py"))
                auth = client["VKTeamsAuth"]()
                await auth.send_code("test@example.org")
                session = await auth.verify_code("test@example.org", "123456")
                api = client["VKTeamsClient"](session)
                try:
                    await api._request("test", {})
                    self.assertEqual(await api.get_file_dlink("file"), "test")
                    self.assertTrue(await api.get_avatar("user"))
                finally:
                    await api.close_session()

        paths = ["wim/auth/clientLogin", "wim/auth/clientLogin", "wim/aim/startSession",
                 "rapi/test", "files/info/file/", "files/avatar/get"]
        self.assertEqual(requests, [("/api/v139/" + path, origin, origin + "/") for path in paths])
