import rclpy
import random
from rclpy.node import Node
from std_msgs.msg import String
from rcl_interfaces.msg import SetParametersResult
from rclpy.parameter_client import AsyncParameterClient


class TurtleDisco(Node):
    """
    Example of creating new parameters and using parameters of another node
    """
    def __init__(self):
        super().__init__("turtle_disco")
        # Define new parameters
        self.declare_parameter("published_text", "TICK")
        self.declare_parameter("timer_period", 1.0)
        # Immediately get values to define a new variable
        self.timer_period = self.get_parameter('timer_period').value
        self.publisher_ = self.create_publisher(String, 'our_topic', 10)
        # Use the startup value of self.timer_period to start a timer
        self.timer = self.create_timer(self.timer_period, self.timer_callback)
        # Set a callback to listen for changes to the 'timer_period' parameter
        self.add_on_set_parameters_callback(self.update_timer_period_callback)
        # Internal counter
        self.i = 0
        self.msg = String()
        self.get_logger().info("Publisher TurtleDisco has been started.")

        # Create a client to set parameters on the turtlesim node
        self.turtlesim_param_client = AsyncParameterClient(self, 'turtlesim')

        # Wait for the service to be available
        while not self.turtlesim_param_client.wait_for_services(timeout_sec=1.0):
            self.get_logger().info('Waiting for turtlesim parameter service to be available...')

    def timer_callback(self):
        self.text_ = self.get_parameter("published_text").value
        self.msg.data = f"{self.text_}: {self.i}"
        self.i += 1
        self.get_logger().info(f'Publishing: "{self.msg.data}"')

        if self.text_ == "TICK":
            self.turtlesim_param_client.set_parameters(
                [
                    rclpy.Parameter("background_b", rclpy.Parameter.Type.INTEGER, random.randint(0,255)),
                    rclpy.Parameter("background_g", rclpy.Parameter.Type.INTEGER, 0)
                ]
            )
        elif self.text_ == "TOCK":
            self.turtlesim_param_client.set_parameters(
                [
                    rclpy.Parameter("background_b", rclpy.Parameter.Type.INTEGER, 0),
                    rclpy.Parameter("background_g", rclpy.Parameter.Type.INTEGER, random.randint(0,255)),
                ]
            )

        self.publisher_.publish(self.msg)

    def update_timer_period_callback(self, params):
        """
        If parameter timer_period changes, we recreate the object
        """
        result = SetParametersResult(successful=True)
        for param in params:
            if param.name == 'timer_period' and param.type_ == rclpy.Parameter.Type.DOUBLE:
                new_period = param.value
                self.get_logger().info(f'Updating timer period to {new_period} seconds')
                # Cancel the old timer and create a new one with the updated period
                self.timer.cancel()
                self.timer = self.create_timer(new_period, self.timer_callback)
                return result
        # Return success, so updates are seen via get_parameter()
        return result


def main(args=None):
    rclpy.init(args=args)
    node = TurtleDisco()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()


if __name__ == "__main__":
    main()
