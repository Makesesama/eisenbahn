#!/usr/bin/env python

import asyncio
import json
import logging
from websockets.asyncio.server import serve

try:
    import RPi.GPIO as GPIO
    GPIO_AVAILABLE = True
except ImportError:
    GPIO_AVAILABLE = False
    print("Warning: RPi.GPIO not available. Running in simulation mode.")

# GPIO Pin Configuration
MOTOR_PIN = 18      # PWM pin for motor speed control
LIGHTS_PIN = 23     # Digital pin for lights
STEAM_PIN = 24      # Digital pin for steam module

# Train state
state = {
    "speed": 0.0,      # 0.0 to 100.0
    "lights": False,
    "steam": False
}

# PWM object for motor control
motor_pwm = None

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def setup_gpio():
    """Initialize GPIO pins and PWM."""
    if not GPIO_AVAILABLE:
        logger.warning("GPIO not available - running in simulation mode")
        return

    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)

    # Setup motor pin with PWM (1000 Hz frequency)
    GPIO.setup(MOTOR_PIN, GPIO.OUT)
    global motor_pwm
    motor_pwm = GPIO.PWM(MOTOR_PIN, 1000)
    motor_pwm.start(0)

    # Setup digital output pins
    GPIO.setup(LIGHTS_PIN, GPIO.OUT)
    GPIO.setup(STEAM_PIN, GPIO.OUT)

    # Initialize to off state
    GPIO.output(LIGHTS_PIN, GPIO.LOW)
    GPIO.output(STEAM_PIN, GPIO.LOW)

    logger.info("GPIO initialized successfully")


def cleanup_gpio():
    """Clean up GPIO resources."""
    if not GPIO_AVAILABLE:
        return

    if motor_pwm:
        motor_pwm.stop()
    GPIO.cleanup()
    logger.info("GPIO cleaned up")


def set_motor_speed(speed_percent):
    """Set motor speed using PWM (0-100%)."""
    state["speed"] = max(0.0, min(100.0, speed_percent))

    if GPIO_AVAILABLE and motor_pwm:
        motor_pwm.ChangeDutyCycle(state["speed"])

    logger.info(f"Motor speed set to {state['speed']}%")


def set_lights(enabled):
    """Turn lights on or off."""
    state["lights"] = enabled

    if GPIO_AVAILABLE:
        GPIO.output(LIGHTS_PIN, GPIO.HIGH if enabled else GPIO.LOW)

    logger.info(f"Lights {'ON' if enabled else 'OFF'}")


def trigger_steam(enabled):
    """Turn steam module on or off."""
    state["steam"] = enabled

    if GPIO_AVAILABLE:
        GPIO.output(STEAM_PIN, GPIO.HIGH if enabled else GPIO.LOW)

    logger.info(f"Steam {'ON' if enabled else 'OFF'}")


async def handle_client(websocket):
    """Handle WebSocket client connections and messages."""
    client_id = f"{websocket.remote_address[0]}:{websocket.remote_address[1]}"
    logger.info(f"Client connected: {client_id}")

    try:
        # Send current state to newly connected client
        await websocket.send(json.dumps({
            "type": "state",
            "data": state
        }))

        async for message in websocket:
            try:
                data = json.loads(message)
                command_type = data.get("type")
                value = data.get("value")

                response = {"type": "ack", "success": False}

                if command_type == "motor":
                    # Set motor speed (0-100)
                    if isinstance(value, (int, float)):
                        set_motor_speed(float(value))
                        response["success"] = True
                        response["speed"] = state["speed"]
                    else:
                        response["error"] = "Invalid speed value"

                elif command_type == "lights":
                    # Toggle lights on/off
                    if value in ["on", "off", True, False]:
                        enabled = value in ["on", True]
                        set_lights(enabled)
                        response["success"] = True
                        response["lights"] = state["lights"]
                    else:
                        response["error"] = "Invalid lights value"

                elif command_type == "steam":
                    # Toggle steam module on/off
                    if value in ["on", "off", True, False]:
                        enabled = value in ["on", True]
                        trigger_steam(enabled)
                        response["success"] = True
                        response["steam"] = state["steam"]
                    else:
                        response["error"] = "Invalid steam value"

                elif command_type == "get_state":
                    # Return current state
                    response["success"] = True
                    response["state"] = state

                else:
                    response["error"] = f"Unknown command type: {command_type}"

                await websocket.send(json.dumps(response))

            except json.JSONDecodeError:
                await websocket.send(json.dumps({
                    "type": "error",
                    "message": "Invalid JSON format"
                }))
            except Exception as e:
                logger.error(f"Error handling message: {e}")
                await websocket.send(json.dumps({
                    "type": "error",
                    "message": str(e)
                }))

    except Exception as e:
        logger.error(f"Client error: {e}")
    finally:
        logger.info(f"Client disconnected: {client_id}")


async def main():
    """Start the WebSocket server."""
    setup_gpio()

    try:
        async with serve(handle_client, "0.0.0.0", 8765) as server:
            logger.info("WebSocket server started on ws://0.0.0.0:8765")
            await server.serve_forever()
    except KeyboardInterrupt:
        logger.info("Server stopping...")
    finally:
        cleanup_gpio()


def run():
    """Entry point for the console script."""
    asyncio.run(main())


if __name__ == "__main__":
    run()
