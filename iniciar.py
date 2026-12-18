from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import os
import tempfile

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "dados"
DATA_FILE = DATA_DIR / "dados.json"
MAX_BYTES = 10 * 1024 * 1024

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self):
        if self.path.split("?")[0] == "/api/dados":
            try:
                payload = DATA_FILE.read_bytes() if DATA_FILE.exists() else b'{"entries":[],"notes":[]}'
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
            except OSError:
                self.send_error(500, "Erro ao ler dados")
            return
        if self.path.split("?")[0].startswith(("/dados", "/.git", "/iniciar.py")):
            self.send_error(403, "Acesso negado")
            return
        super().do_GET()

    def do_PUT(self):
        if self.path != "/api/dados":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 2 or length > MAX_BYTES:
                self.send_error(413, "Tamanho invalido")
                return
            raw = self.rfile.read(length)
            data = json.loads(raw)
            if not isinstance(data, dict) or not isinstance(data.get("entries"), list) or not isinstance(data.get("notes"), list):
                self.send_error(400, "Formato invalido")
                return
            DATA_DIR.mkdir(exist_ok=True)
            fd, temp_path = tempfile.mkstemp(prefix=".dados-", suffix=".tmp", dir=DATA_DIR)
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as stream:
                    json.dump({"entries": data["entries"], "notes": data["notes"]}, stream, ensure_ascii=False, indent=2)
                    stream.flush()
                    os.fsync(stream.fileno())
                os.replace(temp_path, DATA_FILE)
            finally:
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
            self.send_response(204)
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
        except (ValueError, TypeError, json.JSONDecodeError):
            self.send_error(400, "JSON invalido")
        except OSError:
            self.send_error(500, "Erro ao salvar dados")

if __name__ == "__main__":
    server = None
    for port in range(8000, 8021):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    if server is None:
        raise SystemExit("Nao foi possivel abrir uma porta entre 8000 e 8020.")
    print("\nMeusDados iniciado!", flush=True)
    print(f"Copie e cole no navegador: http://localhost:{server.server_port}/", flush=True)
    print(f"Dados locais: {DATA_FILE}", flush=True)
    print("Pressione Ctrl+C para encerrar.\n", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
    finally:
        server.server_close()
