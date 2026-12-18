"""Exercise the unauthenticated preference tool's network boundary."""
import pathlib
import runpy
import socket
import threading
import unittest
import urllib.request


class PreferenceToolBoundary(unittest.TestCase):
    def test_owner_loopback_works_and_wildcard_access_is_refused(self):
        source = pathlib.Path(__file__).resolve().parents[1] / 'aesthetic/preftool/server.py'
        module = runpy.run_path(str(source))
        server = module['ThreadingHTTPServer']((module['BIND_HOST'], 0), module['Handler'])
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            port = server.server_address[1]
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            with opener.open('http://127.0.0.1:%d/' % port, timeout=2) as response:
                self.assertEqual(response.status, 200)
                self.assertIn(b'preference tool', response.read())
            # A wildcard listener accepts this address too; a 127.0.0.1 listener does not.
            with self.assertRaises(ConnectionRefusedError):
                with socket.create_connection(('127.0.0.2', port), timeout=2):
                    pass
        finally:
            server.shutdown()
            server.server_close()
            worker.join(timeout=2)
