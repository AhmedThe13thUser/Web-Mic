import threading
import flask
import network_lib
import qrcode
from flask import request, jsonify, abort
from flask_sock import Sock
from werkzeug.serving import make_server

app = flask.Flask(__name__)

listeners = set()
sock = Sock(app)

@sock.route('/ws/audio')
def audio_socket(ws):
    if not request.is_secure:
        ws.close(1008, "HTTPS required for mic")
        return

    while True:
        chunk = ws.receive()  # Blocks until raw bytes arrive from JS
        if chunk is None:
            print("our sock got destroyed!")
            break  # Client disconnected
        
        print("we got a sock!")
        print(f"Received {len(chunk)} bytes")

        for client in list(listeners):
            try:
                client.send(chunk)
            except Exception:
                listeners.discard(client)

@sock.route('/ws/listen')
def listen_socket(ws):
    if request.is_secure:
        ws.close(1008, "HTTP required for listener")
        return

    listeners.add(ws)
    print("we got a listener!")
    try:
        while ws.receive() is not None:
            pass
    finally:
        print("Our listener Left!")
        listeners.discard(ws)

@app.route('/')
def home():
    if not request.is_secure:
        abort(403, description="Mic page must be accessed over HTTPS (port 5000).")
    with open('index.html', 'r') as f:
        return f.read()

@app.route('/listener')
def listener():
    if request.is_secure:
        abort(403, description="Listener page must be accessed over HTTP (port 5001).")
    with open('listener.html', 'r') as f:
        return f.read()

# Allow /src to be accessible from both HTTP and HTTPS
@app.route('/src/<path:filename>')
def serve_src(filename):
    return flask.send_from_directory('src', filename)

@app.route('/error', methods=['POST'])
def error():
    data = request.get_json(silent=True) or {}
    error_message = data.get('error', 'No error message provided')
    
    print(f"\n\033[91mError: {error_message}\033[0m", flush=True)
    
    return jsonify({'message': 'Error received'}), 200

def print_qr(url):
    qr = qrcode.QRCode()
    qr.add_data(url)
    qr.make(fit=True)
    qr.print_ascii(invert=True)

def run_http():
    # Plain HTTP on port 5001 for OBS listener
    http_server = make_server('0.0.0.0', 5001, app, threaded=True)
    http_server.serve_forever()

if __name__ == '__main__':
    network_info = network_lib.get_network_info()
    if 'network_name' in network_info:
        print(f"Network Name: {network_info['network_name']}")
    print(f"IP Address: {network_info['ip_address']}")

    mic_url = f"https://{network_info['ip_address']}:5000/"
    listener_url = f"http://{network_info['ip_address']}:5001/listener"

    print(f"Mic (HTTPS):      {mic_url}")
    print(f"Listener (HTTP):  {listener_url}")
    print_qr(mic_url)

    # Start HTTP server (port 5001) in background thread
    threading.Thread(target=run_http, daemon=True).start()

    # Start HTTPS server (port 5000) on main thread
    app.run(debug=True, use_reloader=False, port=5000, host='0.0.0.0', ssl_context="adhoc")
