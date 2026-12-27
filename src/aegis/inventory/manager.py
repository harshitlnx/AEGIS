from datetime import datetime, timezone

from aegis.storage.database import (
    initialize_database,
    get_device,
    mark_all_offline,
    save_device,
    get_all_devices,
)


def update_inventory(discovered_devices):

    initialize_database()

    timestamp = datetime.now(timezone.utc).isoformat(
        timespec="seconds"
    )

    results = {
        "new": [],
        "returning": [],
        "known": [],
    }

    # Check previous records before changing statuses
    previous_records = {
        device.mac: get_device(device.mac)
        for device in discovered_devices
    }

    # Devices not found in this completed scan become offline
    mark_all_offline()

    for device in discovered_devices:

        previous = previous_records[device.mac]

        if previous is None:
            category = "new"

        elif previous["status"] == "offline":
            category = "returning"

        else:
            category = "known"

        save_device(device, timestamp)

        results[category].append(device)

    inventory = get_all_devices()

    return results, inventory
