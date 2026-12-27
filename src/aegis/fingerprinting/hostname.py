import socket


class HostnameLookup:

    def identify(self, ip: str) -> str | None:
        try:
            hostname, _, _ = socket.gethostbyaddr(ip)

            return hostname

        except (socket.herror, socket.gaierror, TimeoutError):
            return None
