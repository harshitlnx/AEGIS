import ipaddress
from aegis.fingerprinting.vendor import VendorLookup
from scapy.all import ARP, Ether, srp
from aegis.fingerprinting.hostname import HostnameLookup
from aegis.discovery.models import Device


def discover_devices(
    network: str,
    interface: str,
    timeout: int = 3,
) -> list[Device]:

    # Validate network configuration
    subnet = ipaddress.ip_network(network, strict=False)

    if subnet.version != 4 or not subnet.is_private:
        raise ValueError("Only private IPv4 networks are supported.")

    if subnet.prefixlen < 24:
        raise ValueError("Network scope must be /24 or smaller.")

    if not interface:
        raise ValueError("Network interface is required.")

    print(f"\n[*] Starting AEGIS discovery")
    print(f"[*] Interface: {interface}")
    print(f"[*] Network: {subnet}")

    # Construct ARP discovery request
    request = Ether(
        dst="ff:ff:ff:ff:ff:ff"
    ) / ARP(
        pdst=str(subnet)
    )

    # Send request and collect responses
    answered, unanswered = srp(
        request,
        iface=interface,
        timeout=timeout,
        retry=1,
        verbose=False,
    )

    devices = []

    for sent, received in answered:
        vendor_lookup = VendorLookup() 
        hostname_lookup = HostnameLookup()
        device = Device(
            ip=received.psrc,
            mac=received.hwsrc,
            vendor=vendor_lookup.identify(received.hwsrc),
            hostname=hostname_lookup.identify(received.psrc),
        )

        devices.append(device)

    # Sort devices by IP
    devices.sort(
        key=lambda device: ipaddress.ip_address(device.ip)
    )

    return devices
