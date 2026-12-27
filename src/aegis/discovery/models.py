from dataclasses import dataclass


@dataclass
class Device:
    ip: str
    mac: str
    hostname: str | None = None
    vendor: str | None = None

    def to_dict(self):
        return {
            "ip": self.ip,
            "mac": self.mac,
            "hostname": self.hostname,
            "vendor": self.vendor,
        }
