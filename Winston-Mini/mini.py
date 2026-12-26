"""Winston Mini. Local face direction experiment, no GPIO and no recording."""
import argparse
import base64
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import secrets
import time

HOST, PORT = '127.0.0.1', 8844
ORIGIN = f'http://{HOST}:{PORT}'
IDLE = 3.0
HTML = Path(__file__).with_name('Winston-Mini.html')


def aim(boxes, width, zone=20):
    """Coordinates follow the unmirrored camera. An angle is a visual proxy only."""
    if len(boxes) != 1:
        return {'state': 'lost' if len(boxes) == 0 else 'many', 'deg': 0}
    x, y, w, h = map(int, boxes[0])
    offset = (2 * x + w) / width - 1
    deg = 0 if abs(offset) <= zone / 100 else round(max(-30, min(30, 30 * offset)))
    return {'state': 'left' if deg < 0 else 'right' if deg > 0 else 'center',
            'deg': deg, 'box': [x, y, w, h]}


class Vision:
    def __init__(self):
        import cv2
        self.cv = cv2
        cv2.setNumThreads(2)
        roots = [Path('/usr/share/opencv4/haarcascades'), Path('/usr/share/opencv/haarcascades')]
        if getattr(getattr(cv2, 'data', None), 'haarcascades', None):
            roots += [Path(cv2.data.haarcascades)]
        name = 'haarcascade_frontalface_default.xml'
        path = next((p / name for p in roots if (p / name).is_file()), None)
        if path is None:
            raise RuntimeError('Не найдена модель OpenCV. В Raspberry Pi OS установи opencv-data.')
        self.detector = cv2.CascadeClassifier(str(path))
        if self.detector.empty():
            raise RuntimeError('Ошибка чтения каскада OpenCV')

    def infer(self, frame, zone=20):
        cv = self.cv
        h, w = frame.shape[:2]
        if w > 320:
            frame = cv.resize(frame, (320, round(320*h/w)), interpolation=cv.INTER_AREA)
        frame = frame.copy()
        gray = cv.equalizeHist(cv.cvtColor(frame, cv.COLOR_BGR2GRAY))
        boxes = self.detector.detectMultiScale(gray, scaleFactor=1.12, minNeighbors=5, minSize=(28, 28))
        result = aim(boxes, frame.shape[1], zone)
        for x, y, w, h in boxes:
            color = (90, 237, 191) if len(boxes) == 1 else (45, 202, 255)
            cv.rectangle(frame, (x, y), (x+w, y+h), color, 2)
        ok, jpg = cv.imencode('.jpg', frame, [cv.IMWRITE_JPEG_QUALITY, 78])
        if not ok:
            raise RuntimeError('Не удалось подготовить кадр.')
        result['img'] = base64.b64encode(jpg).decode('ascii')
        return result


class Session:
    def __init__(self, source):
        self.source = source
        self.camera = self.vision = None
        self.last = 0.0
        self.token = secrets.token_urlsafe(24)

    def close(self):
        camera, self.camera = self.camera, None
        if camera is not None:
            if self.source == 'pi':
                camera.close()
            else:
                camera.release()

    def expire(self):
        if self.camera is not None and time.monotonic() - self.last > IDLE:
            self.close()

    def frame(self, zone=20):
        if self.vision is None:
            self.vision = Vision()
        if self.source == 'pi':
            if self.camera is None:
                from picamera2 import Picamera2
                self.camera = Picamera2()
                # Picamera2 RGB888 produces B,G,R bytes in the captured numpy array.
                cfg = self.camera.create_video_configuration(main={'size': (320, 240), 'format': 'RGB888'},
                                                              buffer_count=3)
                self.camera.configure(cfg)
                self.camera.start()
            mat = self.camera.capture_array('main')
        else:
            if self.camera is None:
                self.camera = self.vision.cv.VideoCapture(0)
            ok, mat = self.camera.read()
            if not ok:
                raise RuntimeError('Не удалось открыть веб-камеру. Закрой приложения с камерой.')
        result = self.vision.infer(mat, zone)
        self.last = time.monotonic()
        return result


class Request(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(4)

    def log_message(self, fmt, *args):
        pass

    def send(self, code, data, kind='application/json'):
        self.send_response(code)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Frame-Options', 'DENY')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; frame-ancestors 'none'; base-uri 'none'")
        self.send_header('Content-Type', kind + '; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def local(self):
        return self.headers.get('Host') == f'{HOST}:{PORT}'

    def do_GET(self):
        if not self.local() or self.path != '/':
            self.send(404, b'{}')
            return
        app = self.server.app
        page = HTML.read_text(encoding='utf-8').replace('@@LOCAL_KEY@@', app.token).replace('@@SOURCE@@', app.source)
        self.send(200, page.encode('utf-8'), 'text/html')

    def do_POST(self):
        app = self.server.app
        if not (self.local() and self.headers.get('Origin') == ORIGIN and
                self.headers.get('X-Mini') == app.token):
            self.send(403, b'{}')
            return
        if self.path == '/stop':
            app.close()
            self.send(200, b'{}')
        elif self.path == '/frame':
            try:
                zone = self.headers.get('X-Zone', '20')
                if zone not in {str(n) for n in range(5, 51, 5)}:
                    self.send(400, b'{}')
                    return
                payload = app.frame(int(zone))
            except Exception as exc:
                app.close()
                print('Камера / OpenCV —', exc, flush=True)
                self.send(503, b'{}')
                return
            self.send(200, json.dumps(payload).encode('ascii'))
        else:
            self.send(404, b'{}')


def serve(app):
    with HTTPServer((HOST, PORT), Request) as server:
        server.app = app
        server.timeout = 0.25
        print('Открой в браузере', ORIGIN, '   Выход — Ctrl+C', flush=True)
        try:
            while True:
                server.handle_request()
                app.expire()
        except KeyboardInterrupt:
            pass
        finally:
            app.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', choices=['pi', 'pc'], default='pi')
    serve(Session(parser.parse_args().source))
