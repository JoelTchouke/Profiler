from __future__ import annotations

import argparse
import socketserver
import time


class DeviceRequestHandler(socketserver.BaseRequestHandler):
    delay_ms: int = 15
    mode: str = "normal"

    def handle(self) -> None:
        while True:
            data = self.request.recv(1024)
            if not data:
                break

            message = data.decode("utf-8").strip()

            if self.mode == "drop":
                continue

            if ":" in message:
                command, transaction_id = message.split(":", 1)
            else:
                command, transaction_id = message, "unknown"

            time.sleep(self.delay_ms / 1000.0)

            if self.mode == "malformed":
                response = f"BADREPLY:{transaction_id}\n"
            elif self.mode == "wrong-id":
                response = "PONG:wrongid\n"
            else:
                if command == "PING":
                    response = f"PONG:{transaction_id}\n"
                else:
                    response = f"ERR:{transaction_id}\n"

            self.request.sendall(response.encode("utf-8"))


class ThreadedTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True


def main() -> None:
    parser = argparse.ArgumentParser(description="Fake device simulator")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9000)
    parser.add_argument("--delay-ms", type=int, default=15)
    parser.add_argument(
        "--mode",
        choices=["normal", "drop", "malformed", "wrong-id"],
        default="normal",
    )
    args = parser.parse_args()

    DeviceRequestHandler.delay_ms = args.delay_ms
    DeviceRequestHandler.mode = args.mode

    with ThreadedTCPServer((args.host, args.port), DeviceRequestHandler) as server:
        print(
            f"Fake device listening on {args.host}:{args.port} "
            f"(delay={args.delay_ms} ms, mode={args.mode})"
        )
        server.serve_forever()


if __name__ == "__main__":
    main()