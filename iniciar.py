from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import errno

HOST = "127.0.0.1"
PORTS = range(8000, 8021)

if __name__ == "__main__":
    server = None
    errors = []
    for port in PORTS:
        try:
            server = ThreadingHTTPServer((HOST, port), SimpleHTTPRequestHandler)
            break
        except OSError as exc:
            errors.append(f"{port}: {exc}")
    if server is None:
        raise SystemExit(
            "Nao foi possivel abrir nenhuma porta de 8000 a 8020.\n"
            "Verifique bloqueios do Windows ou antivirus.\n"
            + "\n".join(errors)
        )
    url = f"http://localhost:{server.server_port}/"
    print("\nMeusDados iniciado!", flush=True)
    print(f"Copie e cole no navegador: {url}", flush=True)
    print("Pressione Ctrl+C para encerrar.\n", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
    finally:
        server.server_close()
