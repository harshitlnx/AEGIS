from manuf import MacParser


class VendorLookup:

    def __init__(self):
        self.parser = MacParser()

    def identify(self, mac: str) -> str | None:
        try:
            vendor = self.parser.get_manuf(mac)

            if vendor:
                return vendor

            return None

        except (ValueError, TypeError):
            return None
