"""Simulated soil moisture sensor and pump for Smart Irrigation.

Default: sends readings to AWS IoT Core and obeys the pump command that the
Lambda function writes to the device shadow.
Use --local to run on your own computer with no AWS at all.
"""
import argparse
import json
import random
import time
from datetime import datetime, timezone

DRY_BELOW = 30  # local mode only: pump turns on below this moisture %
WET_ABOVE = 60  # local mode only: pump turns off above this moisture %


def next_moisture(moisture, pump_on):
    """Soil gets wetter while pumping and slowly dries otherwise."""
    change = random.uniform(4, 8) if pump_on else -random.uniform(1, 4)
    return max(0.0, min(100.0, moisture + change))


def local_decision(moisture, pump_on):
    if moisture < DRY_BELOW:
        return True
    if moisture > WET_ABOVE:
        return False
    return pump_on


class AwsLink:
    """Publishes readings and reads the pump command from the device shadow."""

    def __init__(self, sensor_id):
        import boto3  # imported here so --local works without boto3

        endpoint = boto3.client("iot").describe_endpoint(
            endpointType="iot:Data-ATS")["endpointAddress"]
        self.data = boto3.client("iot-data", endpoint_url=f"https://{endpoint}")
        self.sensor_id = sensor_id

    def publish(self, reading):
        self.data.publish(
            topic=f"farm/{self.sensor_id}/telemetry",
            qos=1,
            payload=json.dumps(reading),
        )

    def desired_pump(self):
        """Returns True/False from the shadow, or None if there is no command yet."""
        try:
            response = self.data.get_thing_shadow(thingName=self.sensor_id)
        except self.data.exceptions.ResourceNotFoundException:
            return None
        shadow = json.loads(response["payload"].read())
        return shadow.get("state", {}).get("desired", {}).get("pump_on")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", action="store_true", help="run without AWS")
    parser.add_argument("--interval", type=float, default=5, help="seconds between readings")
    parser.add_argument("--sensor-id", default="field-1")
    args = parser.parse_args()

    link = None if args.local else AwsLink(args.sensor_id)
    moisture, pump_on = 45.0, False
    try:
        while True:
            moisture = next_moisture(moisture, pump_on)
            if link is None:
                pump_on = local_decision(moisture, pump_on)
            reading = {
                "sensor_id": args.sensor_id,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "moisture": round(moisture, 1),
                "pump_on": pump_on,
            }
            print(json.dumps(reading), flush=True)
            if link is not None:
                link.publish(reading)
                command = link.desired_pump()
                if command is not None:
                    pump_on = command
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\nSimulator stopped.")


if __name__ == "__main__":
    main()
