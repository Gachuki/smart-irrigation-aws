"""Simulated soil moisture sensor and pump for Smart Irrigation (stage 1)."""
import json
import random
import time
from datetime import datetime, timezone

DRY_BELOW = 30  # pump turns on below this moisture %
WET_ABOVE = 60  # pump turns off above this moisture %


def next_moisture(moisture, pump_on):
    """Soil gets wetter while pumping and slowly dries otherwise."""
    change = random.uniform(4, 8) if pump_on else -random.uniform(1, 4)
    return max(0.0, min(100.0, moisture + change))


def pump_decision(moisture, pump_on):
    """Two thresholds stop the pump rapidly switching on and off."""
    if moisture < DRY_BELOW:
        return True
    if moisture > WET_ABOVE:
        return False
    return pump_on


def main():
    moisture, pump_on = 45.0, False
    try:
        while True:
            moisture = next_moisture(moisture, pump_on)
            pump_on = pump_decision(moisture, pump_on)
            print(json.dumps({
                "sensor_id": "field-1",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "moisture": round(moisture, 1),
                "pump_on": pump_on,
            }), flush=True)
            time.sleep(2)
    except KeyboardInterrupt:
        print("\nSimulator stopped.")


if __name__ == "__main__":
    main()
