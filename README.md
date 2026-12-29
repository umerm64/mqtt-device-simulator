# MQTT device simulator

Test how a telemetry consumer handles missing and repeated messages before the hardware arrives. Python 3.10+ is sufficient for offline mode.

    python simulate.py --devices 1 --ticks 6 --drop-every 3 --duplicate-every 2
    python -m unittest

Expect sequence numbers 0, 1, 1, 3, 3, 4. Drops take precedence over repeats. A consumer that deduplicates on topic, boot and sequence should keep four distinct records. Boot IDs repeat between runs so reset your test state.

## Publish to a local development broker

Start a disposable MQTT broker listening on 127.0.0.1 port 1883. In a separate terminal, subscribe with `mosquitto_sub -h 127.0.0.1 -t 'lab/+/telemetry' -v`. Then run in a virtual environment

    python -m pip install paho-mqtt==2.1.0
    python simulate.py --publish-local --devices 2 --ticks 5

Each device publishes a JSON payload to its own topic at approximately two-second intervals with QoS 1. Standard output includes the topic and payload. Deliberate duplicates are application events, not MQTT packet retransmissions. The local mode uses one client for all devices and no authentication. Use only an isolated test broker.

Compare the payload with the [ESP32 telemetry starter](https://github.com/umerm64/esp32-telemetry-starter).

[Discuss an IoT integration with Umer](https://umerarshad.dev/?utm_source=github&utm_medium=readme&utm_campaign=mqtt#contact)
