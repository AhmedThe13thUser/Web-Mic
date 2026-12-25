import flask
import network_lib
import qrcode
from flask import request,jsonify
from flask_sock import Sock


https = True  # Set to True if you want to run the server with HTTPS, False for HTTP
app = flask.Flask(__name__)

listeners = set()
sock = Sock(app)
@sock.route('/ws/audio')
def audio_socket(ws):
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
    with open('index.html', 'r') as f:
        return f.read()

@app.route('/listener')
def listener():
    with open('listener.html', 'r') as f:
        return f.read()


#allow the /src to be accessible from the web flask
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

    # Prints directly to the terminal
    qr.print_ascii(invert=True)

if __name__ == '__main__':
    network_info = network_lib.get_network_info()
    # print("\n\n --- Network Information:")
    if 'network_name' in network_info:
        print(f"Network Name: {network_info['network_name']}")
        pass
    print(f"IP Address: {network_info['ip_address']}")
    ip = f"https://{network_info['ip_address']}:5000" if https else f"http://{network_info['ip_address']}:5000"
    print_qr(ip)
    # print(f"we are running on {ip}")
    # print("\n --- Starting Flask Server...")



    app.run(debug=True,port=5000, host='0.0.0.0', ssl_context="adhoc") if https else app.run(debug=True,port=5000, host='0.0.0.0')