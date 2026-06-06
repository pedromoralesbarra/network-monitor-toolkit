import socket
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from app.monitor import run_monitor
from app.schemas import MonitorRequest, MonitorTarget


def test_dns_check_for_localhost() -> None:
    request = MonitorRequest(targets=[MonitorTarget(host="localhost", check_type="dns")])

    run = run_monitor(request)

    assert run.summary.total == 1
    assert run.summary.ok == 1
    assert run.results[0].status == "ok"


def test_tcp_check_open_port() -> None:
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(("127.0.0.1", 0))
    server.listen(1)
    port = server.getsockname()[1]

    def accept_once() -> None:
        conn, _ = server.accept()
        conn.close()
        server.close()

    thread = threading.Thread(target=accept_once, daemon=True)
    thread.start()

    request = MonitorRequest(
        targets=[MonitorTarget(host="127.0.0.1", check_type="tcp", port=port)]
    )
    run = run_monitor(request)

    assert run.summary.ok == 1
    assert run.results[0].status == "ok"


def test_http_check_local_server() -> None:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"ok")

        def log_message(self, format, *args) -> None:
            return

    server = HTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_port
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        request = MonitorRequest(
            targets=[
                MonitorTarget(
                    host="127.0.0.1",
                    check_type="http",
                    port=port,
                    scheme="http",
                )
            ]
        )
        run = run_monitor(request)
    finally:
        server.shutdown()

    assert run.summary.ok == 1
    assert run.results[0].http_status == 200
