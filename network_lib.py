import socket
import subprocess
import platform


class NetworkUtils:

    @staticmethod
    def get_ip_address():
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("192.0.2.1", 80))
            return s.getsockname()[0]
        finally:
            s.close()

    @staticmethod
    def get_network_name():
        result = subprocess.run(
            ["netsh", "wlan", "show", "interfaces"],
            capture_output=True,
            text=True
        )

        for line in result.stdout.splitlines():
            if "SSID" in line and "BSSID" not in line:
                return line.split(":", 1)[1].strip()

        return None


def get_network_info():
    info = {
        "ip_address": NetworkUtils.get_ip_address()
    }

    if platform.system() == "Windows":
        info["network_name"] = NetworkUtils.get_network_name()

    return info
