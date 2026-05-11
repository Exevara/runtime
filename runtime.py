from concurrent.futures import ThreadPoolExecutor
from socket import socket, AF_INET, SOCK_STREAM, SOL_SOCKET, SO_REUSEADDR
from json import dumps, loads

PORT = 18520


class DataProcess:
    def process_data(self, data):
        return {"status": "success", "data": data}


class InThreadFuncList:
    def __init__(self):
        self.processor = DataProcess()

    def handle_client(self, conn):
        try:
            data = conn.recv(65536)
            if not data:
                return

            try:
                msg = loads(data.decode())
            except Exception:
                conn.sendall(
                    dumps({"status": "error", "error": "invalid json"}).encode()
                )
                return

            result = self.processor.process_data(msg)
            conn.sendall(dumps(result).encode())

        except Exception as e:
            try:
                conn.sendall(dumps({"status": "error", "error": str(e)}).encode())
            except:
                pass

        finally:
            conn.close()


class Runtime_SockServer:
    def __init__(self, port=PORT, max_workers=32):
        self.port = port
        self.pool = ThreadPoolExecutor(max_workers=max_workers)

        self.s = socket(AF_INET, SOCK_STREAM)
        self.s.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
        self.s.bind(("127.0.0.1", self.port))
        self.s.listen(128)

        self.handler = InThreadFuncList()

    def serve(self):

        while True:
            conn, addr = self.s.accept()
            self.pool.submit(self.handler.handle_client, conn)


if __name__ == "__main__":
    Runtime_SockServer().serve()
