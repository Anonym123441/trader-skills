import importlib.util
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "grusel")


def test_scene_is_made_and_kept(tmp_path, monkeypatch):
    comfy = tmp_path / "ComfyUI"
    (comfy / "input").mkdir(parents=True)
    (comfy / "output").mkdir()
    seen = []

    class Fake(BaseHTTPRequestHandler):
        def reply(self, body):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(json.dumps(body).encode())

        def do_POST(self):
            g = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["prompt"]
            seen.append(g)
            self.reply({"prompt_id": "j"})

        def do_GET(self):
            if len(seen) < 2:  # first question: still running
                seen.append(None)
                return self.reply({})
            (comfy / "output" / f"{seen[0]['12']['inputs']['filename_prefix']}_00001_.mp4").write_bytes(b"video")
            self.reply({"j": {"status": {"status_str": "success"}}})

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), Fake)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    out = tmp_path / "drive"
    out.mkdir()
    for k, v in {"ROOT": tmp_path, "OUT": out, "API": f"http://127.0.0.1:{srv.server_port}", "WAIT": "0"}.items():
        monkeypatch.setenv("SZENEN_" + k, str(v))
    spec = importlib.util.spec_from_file_location("szenen", os.path.join(HERE, "szenen.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    scenes = json.load(open(os.path.join(HERE, "szenen.json"), encoding="utf-8"))
    assert all(os.path.exists(os.path.join(HERE, s["bild"])) for s in scenes)
    assert m.missing(scenes) == scenes
    m.make(scenes[0], None)
    srv.shutdown()
    assert (out / f"{scenes[0]['name']}.mp4").read_bytes() == b"video"
    assert m.missing(scenes) == scenes[1:]  # a new start continues here
    g = seen[0]
    for n in g.values():  # every connection points to an existing step
        for v in n["inputs"].values():
            assert not isinstance(v, list) or v[0] in g
