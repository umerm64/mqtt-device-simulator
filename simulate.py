"""Generate deterministic ESP32-style telemetry for local integration tests."""
import argparse
import json
import time


def events(devices, ticks, drop, duplicate):
    for tick in range(1, ticks + 1):
        if drop and tick % drop == 0:
            continue
        for device in range(1, devices + 1):
            topic = f"lab/device-{device:02}/telemetry"
            data = {"boot": device, "seq": tick - 1, "uptime_ms": tick * 2000,
                    "heap_bytes": 220000 - tick % 50, "online": True,
                    "rssi_dbm": -55 - (device + tick) % 12}
            yield tick, topic, data
            if duplicate and tick % duplicate == 0:
                yield tick, topic, data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--devices", type=int, default=2)
    parser.add_argument("--ticks", type=int, default=5)
    parser.add_argument("--drop-every", type=int, default=0)
    parser.add_argument("--duplicate-every", type=int, default=0)
    parser.add_argument("--publish-local", action="store_true")
    args = parser.parse_args()
    if not (1 <= args.devices <= 50 and 1 <= args.ticks <= 10000):
        parser.error("Use 1–50 devices and 1–10000 ticks")
    if min(args.drop_every, args.duplicate_every) < 0:
        parser.error("Intervals must be nonnegative")
    client = None
    if args.publish_local:
        import paho.mqtt.client as mqtt
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        client.connect("127.0.0.1", 1883)
        client.loop_start()
    try:
        last = 1
        for tick, topic, data in events(args.devices, args.ticks, args.drop_every,
                                        args.duplicate_every):
            if client:
                time.sleep(2 * (tick - last))
                last = tick
                result = client.publish(topic, json.dumps(data), qos=1)
                result.wait_for_publish(timeout=5)
                if not result.is_published():
                    raise TimeoutError("Local broker did not acknowledge message")
            print(json.dumps({"topic": topic, "payload": data}), flush=True)
    finally:
        if client:
            client.disconnect()
            client.loop_stop()


if __name__ == "__main__":
    main()
