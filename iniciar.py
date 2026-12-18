from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import webbrowser

HOST = "127.0.0.1"
PORT = 8000
URL = f"http://localhost:{PORT}/"

if __name__ == "__main__":
    try:
        server = ThreadingHTTPServer((HOST, PORT), SimpleHTTPRequestHandler)
    except OSError as exc:
        raise SystemExit(f"Nao foi possivel iniciar na porta {PORT}: {exc}")
    print("\nMeusDados iniciado!", flush=True)
    print(f"Copie e cole no navegador: {URL}", flush=True)
    print("Pressione Ctrl+C para encerrar.\n", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
    finally:
        server.server_close()
