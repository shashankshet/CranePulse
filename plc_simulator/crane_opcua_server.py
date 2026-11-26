
import time
import random
import math
from datetime import datetime, timezone

from opcua import Server, ua


ENDPOINT = "opc.tcp://0.0.0.0:4840/crane/server/"
NAMESPACE_URI = "urn:cranepulse:crane:demo"


def create_variable(parent, namespace, name, value, variant_type):
    node = parent.add_variable(
        ua.NodeId(name, namespace),
        name,
        ua.Variant(value, variant_type)
    )
    return node


def main():
    server = Server()
    server.set_endpoint(ENDPOINT)
    server.set_server_name("CranePulse Mock PLC")

    namespace = server.register_namespace(NAMESPACE_URI)

    objects = server.get_objects_node()

    crane = objects.add_object(
        ua.NodeId("Crane001", namespace),
        "CRN-001"
    )

    # Initial PLC values
    tags = {
        "HoistMotorTemperature": (70.0, ua.VariantType.Float),
        "HoistMotorCurrent": (25.0, ua.VariantType.Float),
        "HoistMotorRPM": (1200.0, ua.VariantType.Float),
        "GearboxTemperature": (55.0, ua.VariantType.Float),
        "GearboxVibration": (2.0, ua.VariantType.Float),
        "CraneLoad": (0.0, ua.VariantType.Float),
        "OperatingHours": (4286.5, ua.VariantType.Float),
        "BrakeCycleCount": (182450, ua.VariantType.Int32),
        "BrakeEngaged": (True, ua.VariantType.Boolean),
        "WindSpeed": (15.0, ua.VariantType.Float),
        "OverloadTrip": (False, ua.VariantType.Boolean),
        "EmergencyStop": (False, ua.VariantType.Boolean),
    }

    nodes = {}

    for name, (value, variant_type) in tags.items():
        nodes[name] = create_variable(
            crane, namespace, name, value, variant_type
        )

    # Optional PLC metadata
    nodes["MachineStatus"] = create_variable(
        crane, namespace, "MachineStatus",
        "IDLE", ua.VariantType.String
    )

    nodes["LastUpdated"] = create_variable(
        crane, namespace, "LastUpdated",
        datetime.now(timezone.utc).isoformat(),
        ua.VariantType.String
    )

    # Simulation state
    motor_temp = 70.0
    gearbox_temp = 55.0
    vibration = 2.0
    operating_hours = 4286.5
    brake_cycles = 182450

    iteration = 0

    print("Starting CranePulse OPC UA Server...")
    print(f"Endpoint: {ENDPOINT}")

    server.start()

    print("Crane PLC simulator is running.")
    print("Press CTRL+C to stop.")

    try:
        while True:
            iteration += 1

            # Simulate crane operating cycles
            running = (iteration % 30) < 22

            if running:
                load = random.uniform(2.0, 10.0)

                motor_temp += random.uniform(-0.1, 0.8)
                gearbox_temp += random.uniform(-0.1, 0.4)

                vibration += random.uniform(-0.05, 0.12)

                motor_current = 20 + load * 2 + random.uniform(-2, 2)
                motor_rpm = random.uniform(1200, 1500)

                operating_hours += 1 / 3600

                if iteration % 8 == 0:
                    brake_cycles += 1

                brake_engaged = False
                machine_status = "RUNNING"

            else:
                load = 0.0

                motor_temp -= random.uniform(0.1, 0.4)
                gearbox_temp -= random.uniform(0.1, 0.3)

                vibration -= random.uniform(0.01, 0.06)

                motor_current = random.uniform(2, 5)
                motor_rpm = 0

                brake_engaged = True
                machine_status = "IDLE"

            # Inject a gradual gearbox deterioration event
            # after approximately 60 simulation cycles.
            if iteration > 60:
                vibration += 0.035
                gearbox_temp += 0.08

            # Keep simulation values within realistic demo bounds
            motor_temp = max(35, min(motor_temp, 110))
            gearbox_temp = max(30, min(gearbox_temp, 100))
            vibration = max(0.5, min(vibration, 12))

            wind_speed = random.uniform(5, 30)

            # Demonstration of independent safety signals
            overload = load > 9.5

            # Update PLC nodes
            values = {
                "HoistMotorTemperature": motor_temp,
                "HoistMotorCurrent": motor_current,
                "HoistMotorRPM": motor_rpm,
                "GearboxTemperature": gearbox_temp,
                "GearboxVibration": vibration,
                "CraneLoad": load,
                "OperatingHours": operating_hours,
                "BrakeCycleCount": brake_cycles,
                "BrakeEngaged": brake_engaged,
                "WindSpeed": wind_speed,
                "OverloadTrip": overload,
                "EmergencyStop": False,
            }

            for name, value in values.items():
                nodes[name].set_value(value)

            nodes["MachineStatus"].set_value(machine_status)

            nodes["LastUpdated"].set_value(
                datetime.now(timezone.utc).isoformat()
            )

            print(
                f"[{datetime.now().strftime('%H:%M:%S')}] "
                f"Status={machine_status} | "
                f"Temp={motor_temp:.1f}°C | "
                f"Vibration={vibration:.2f} mm/s | "
                f"Load={load:.2f} tonnes"
            )

            time.sleep(1)

    except KeyboardInterrupt:
        print("\nStopping crane simulator...")

    finally:
        server.stop()
        print("OPC UA server stopped.")


if __name__ == "__main__":
    main()
