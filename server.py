#!/usr/bin/env python3
"""
Local dev server for Bowling Machine Controller.
Serves static files and handles POST /generate to regenerate bowling_data.json.

Usage:
    python3 server.py
    Then open http://localhost:8080 in a browser.
"""
import gzip
import importlib.util
import io
import json
import os
import re
import shutil
import sys
from http.server import HTTPServer, SimpleHTTPRequestHandler

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

VALID_CENTRES = {'BLR', 'HOU', 'NYC'}
VALID_LANES = {
    'BLR': {1, 2},
    'HOU': {1, 2, 3, 4, 5, 6, 7},
    'NYC': {1, 2, 3, 4, 5},
}

DEFAULT_JSON = os.path.join(BASE_DIR, 'Configs', 'default.json')


def load_lane_module(centre, lane):
    """Load laneNmain.py from Configs/{centre}/ without polluting sys.modules."""
    path = os.path.join(BASE_DIR, 'Configs', centre, f'lane{lane}main.py')
    spec = importlib.util.spec_from_file_location(f'_{centre}_lane{lane}main', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def update_lane_defaults(centre, lane, rpm_map, speed_group_tuning):
    """Write rpm_map and speed_group_tuning back into the lane Python file's _LANE_DEFAULTS block."""
    path = os.path.join(BASE_DIR, 'Configs', centre, f'lane{lane}main.py')
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    if 'LANE_DEFAULTS_BEGIN' not in content:
        return  # file not patched — skip silently
    new_defaults = json.dumps({'rpm_map': rpm_map, 'speed_group_tuning': speed_group_tuning}, indent=4)
    new_block = (
        '# ── LANE_DEFAULTS_BEGIN ────────────────────────────────────────────────────\n'
        f'_LANE_DEFAULTS = {new_defaults}\n'
        '# ── LANE_DEFAULTS_END ──────────────────────────────────────────────────────'
    )
    content = re.sub(
        r'# ── LANE_DEFAULTS_BEGIN ─+\n_LANE_DEFAULTS = \{.*?\}\n# ── LANE_DEFAULTS_END ─+',
        new_block,
        content,
        flags=re.DOTALL,
    )
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/default-config':
            try:
                if not os.path.exists(DEFAULT_JSON):
                    self._json(404, {'status': 'not found'})
                    return
                with open(DEFAULT_JSON, 'r', encoding='utf-8') as f:
                    full = json.load(f)
                meta = full.get('generation_metadata', {})
                self._json(200, {'status': 'ok', 'generation_metadata': meta})
            except Exception as exc:
                self._json(500, {'status': 'error', 'message': str(exc)})
        elif self.path.split('?')[0].endswith('.json'):
            # Serve JSON files with gzip compression — the zone-based JSON is 6+ MB raw
            # but compresses to ~400 KB, preventing BrokenPipeError on slow connections.
            file_path = self.translate_path(self.path)
            if not os.path.isfile(file_path):
                self.send_error(404, 'File not found')
                return
            try:
                with open(file_path, 'rb') as f:
                    raw = f.read()
                accept_enc = self.headers.get('Accept-Encoding', '')
                if 'gzip' in accept_enc:
                    buf = io.BytesIO()
                    with gzip.GzipFile(fileobj=buf, mode='wb', compresslevel=6) as gz:
                        gz.write(raw)
                    body = buf.getvalue()
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self.send_header('Content-Encoding', 'gzip')
                    self.send_header('Content-Length', str(len(body)))
                    self.send_header('Cache-Control', 'no-store')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(body)
                else:
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self.send_header('Content-Length', str(len(raw)))
                    self.send_header('Cache-Control', 'no-store')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(raw)
            except BrokenPipeError:
                pass  # client disconnected mid-transfer — not a server error
            except Exception as exc:
                self._json(500, {'status': 'error', 'message': str(exc)})
        else:
            super().do_GET()

    def do_POST(self):
        if self.path == '/generate':
            try:
                length = int(self.headers['Content-Length'])
                body = json.loads(self.rfile.read(length))

                centre = body.get('centre', 'BLR')
                lane   = int(body.get('lane', 1))

                if centre not in VALID_CENTRES:
                    self._json(400, {'status': 'error', 'message': f'Unknown centre: {centre}'})
                    return
                if lane not in VALID_LANES.get(centre, set()):
                    self._json(400, {'status': 'error', 'message': f'Unknown lane {lane} for {centre}'})
                    return

                rpm_map            = {int(k): float(v) for k, v in body.get('rpm_map', {}).items()}
                speed_group_tuning = body.get('speed_group_tuning', {})

                mod         = load_lane_module(centre, lane)
                generate_fn = mod.generate_minimal_bowling_dataset_with_rpm_map

                out_lane         = os.path.join(BASE_DIR, 'Configs', centre, f'lane{lane}.json')
                out_root         = os.path.join(BASE_DIR, 'bowling_data.json')
                out_pitch_map    = os.path.join(BASE_DIR, 'Configs', centre, 'pitch-mapping.json')

                # 1. Generate into Configs/{centre}/lane{n}.json
                generate_fn(
                    speed_rpm_map=rpm_map,
                    speed_group_tuning=speed_group_tuning,
                    output_filename=out_lane,
                )
                # 2. Copy to root bowling_data.json
                shutil.copy2(out_lane, out_root)
                # 3. Copy to Configs/{centre}/pitch-mapping.json
                shutil.copy2(out_lane, out_pitch_map)
                # 4. Write calibration back into the Python source file
                update_lane_defaults(centre, lane, rpm_map, speed_group_tuning)

                size_bytes = os.path.getsize(out_lane)
                self._json(200, {
                    'status': 'ok',
                    'size_kb': round(size_bytes / 1024, 1),
                    'size_mb': round(size_bytes / (1024 * 1024), 2),
                    'centre': centre,
                    'lane': lane,
                })

            except Exception as exc:
                self._json(500, {'status': 'error', 'message': str(exc)})

        elif self.path == '/set-default':
            try:
                length = int(self.headers['Content-Length'])
                body   = json.loads(self.rfile.read(length))
                centre = body.get('centre', 'BLR')
                lane   = int(body.get('lane', 1))

                if centre not in VALID_CENTRES:
                    self._json(400, {'status': 'error', 'message': f'Unknown centre: {centre}'})
                    return
                if lane not in VALID_LANES.get(centre, set()):
                    self._json(400, {'status': 'error', 'message': f'Unknown lane {lane} for {centre}'})
                    return

                src = os.path.join(BASE_DIR, 'Configs', centre, f'lane{lane}.json')
                if not os.path.exists(src):
                    self._json(404, {'status': 'error', 'message': f'No JSON for {centre} Lane {lane} — generate it first.'})
                    return

                shutil.copy2(src, DEFAULT_JSON)
                self._json(200, {'status': 'ok', 'centre': centre, 'lane': lane})

            except Exception as exc:
                self._json(500, {'status': 'error', 'message': str(exc)})

        else:
            self._json(404, {'status': 'not found'})

    def end_headers(self):
        if self.path and ('.json' in self.path or '.js' in self.path):
            self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def _json(self, code, data):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', len(body))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(body)

    def handle_error(self, request, client_address):
        # BrokenPipeError just means the client closed the connection — not a server fault.
        import traceback
        if issubclass(sys.exc_info()[0], BrokenPipeError):
            return
        traceback.print_exc()

    def log_message(self, fmt, *args):
        print(f'  {self.address_string()}  {fmt % args}')


if __name__ == '__main__':
    port = 8080
    os.chdir(BASE_DIR)
    httpd = HTTPServer(('localhost', port), Handler)
    print(f'Bowling Machine Server running at http://localhost:{port}')
    print('Press Ctrl+C to stop.')
    httpd.serve_forever()
