# Web-Mic 🎙️

**Turn your iPhone into a microphone for your Windows PC.**

Don't have a dedicated microphone, but have a phone with a good-quality microphone? Web-Mic lets you use your phone as a wireless microphone and stream its audio directly to your laptop

## Why this project?
Its mostly Aimed for IPhone (androids have good FREE alternatives), but when i tried to look for a good program to use for this situation, i couldnt find any

I'm making this project to use my iphone as a mic, and to help any person looking for a way to use theirs as on as well 😊

## Requirements

- Python 3
- An iPhone with a browser and a Windows PC on the same Wi-Fi network
- OBS Studio, if you want to use Web-Mic as an OBS audio source

## Installation

### Clone the repo:
```bash
git clone https://github.com/AhmedThe13thUser/Web-Mic.git
```
### Navigate to the project directory:
```bash
cd Web-Mic
```

### Install Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

## How To Use?

### 1. Start the Server

Run the server:

```bash
python server.py
```
The server prints the laptop's LAN IP address, the mic and listener urls and a QR
code for opening the listening url on ur phone

### 2. Connect Your Devices

Make sure your iPhone and PC are connected to the same Wi-Fi network

**On your iPhone:**

Open the printed **Mic (HTTPS)** URL in Safari:

```text
https://<PC-LAN-IP>:5000/
```

Allow microphone access, then tap **Start Microphone**

**In OBS:**

Add a **Browser** source and set its URL to the printed **Listener (HTTP)**
address:

```text
http://<PC-LAN-IP>:5001/listener
```

Use the PC's LAN IP address, not `localhost`. In the OBS Browser source
properties, enable **Control audio via OBS** if you want the source to appear in
the OBS audio mixer

The mic page is served over HTTPS on port 5000 because mobile browsers require a
secure context for microphone access. The listener page is served over HTTP on
port 5001 for OBS

## Audio defaults

- Worklet chunk size: **1024 samples** (about 21 ms at 48 kHz)
- Listener safe delay: **40 ms**
- Browser microphone processing: noise suppression, echo cancellation, and
  automatic gain control are enabled

## My Testing Environment

| Component | Device |
|---|---|
| Operating System | Windows 11 |
| Phone | iPhone 17 (Base Model) |
| Browser | Google Chrome |
| Programming Language | Python 3.14.11 |

## Project Status

🚧 Currently under development

Features, compatibility, and setup instructions may change as the project evolves

## Contributing

Suggestions, bug reports, and contributions are welcome!

If you encounter an issue, feel free to open a GitHub Issue

## Author

### **Ahmed**

### GitHub: [@AhmedThe13thUser](https://github.com/AhmedThe13thUser)

---

*Built to solve a problem I personally had.*