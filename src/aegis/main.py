import argparse

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from aegis.discovery.scanner import discover_devices
from aegis.inventory.manager import update_inventory

console = Console()


def main():

    parser = argparse.ArgumentParser(
        description="AEGIS Network Security Platform"
    )

    parser.add_argument(
        "--scan",
        action="store_true",
        help="Discover devices on your configured network",
    )

    parser.add_argument(
        "--network",
        default="192.168.29.0/24",
        help="Authorized private IPv4 subnet",
    )

    parser.add_argument(
        "--interface",
        default="wlan0",
        help="Network interface to use",
    )

    args = parser.parse_args()

    console.print(
        Panel(
            "[bold cyan]AEGIS[/bold cyan]\n"
            "[white]Network Defence & Intelligence[/white]\n\n"
            "[green]System initialized successfully.[/green]",
            title="AEGIS v0.2.0",
            border_style="cyan",
        )
    )

    if not args.scan:
        console.print(
            "\n[yellow]Use --scan to start discovery.[/yellow]"
        )
        return

    try:
        devices = discover_devices(
            network=args.network,
            interface=args.interface,
        )

        results, inventory = update_inventory(devices)

        console.print("\n[bold cyan]Discovery Summary[/bold cyan]")

        console.print(
            f"[green]New devices: {len(results['new'])}[/green]"
        )
        console.print(
            f"[yellow]Returning devices: "
            f"{len(results['returning'])}[/yellow]"
        )
        console.print(
            f"[blue]Previously known: "
            f"{len(results['known'])}[/blue]"
        )

        table = Table(
            title="AEGIS Device Inventory",
            border_style="cyan",
        )

        table.add_column("IP Address", style="green")
        table.add_column("MAC Address", style="cyan")
        table.add_column("Vendor", style="magenta")
        table.add_column("Hostname")
        table.add_column("Status")

        for device in inventory:

            status = device["status"]

            status_style = (
                "green" if status == "online" else "red"
            )

            table.add_row(
                device["ip"],
                device["mac"],
                device["vendor"] or "Unknown",
                device["hostname"] or "Unknown",
                f"[{status_style}]{status.upper()}[/{status_style}]",
            )

        console.print(table)

        console.print(
            f"\n[bold green]Inventory updated. "
            f"{len(inventory)} total device records.[/bold green]"
        )

    except (ValueError, OSError, PermissionError) as error:
        console.print(f"\n[bold red]Error:[/bold red] {error}")


if __name__ == "__main__":
    main()
