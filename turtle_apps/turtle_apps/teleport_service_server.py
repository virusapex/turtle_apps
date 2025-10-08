import rclpy
from rclpy.node import Node
from turtlesim.srv import TeleportAbsolute
from example_interfaces.srv import Trigger


class TeleportService(Node):
    """
    Example of creating and using a Turtlesim Teleport service from a Python client
    """
    def __init__(self):
        super().__init__('teleport_service_server')
        # Creating our own teleport service
        self.srv = self.create_service(Trigger, 'teleport_to_pose', self.teleport_callback)
        self.get_logger().info('Teleport service server has been started.')
        # Subscribing to existing teleport from turtlesim
        self.cli = self.create_client(TeleportAbsolute, 'turtle1/teleport_absolute')
        # Safety flag
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for /turtle1/teleport_absolute service to be available...')

    def teleport_callback(self, request, response):
        """
        Callback for our service server.
        It gets called when a client sends a request to '/teleport_to_pose'.
        """
        self.get_logger().info('Received request to teleport!')

        req = TeleportAbsolute.Request()
        req.x = 5.5
        req.y = 5.5
        req.theta = 0.0  # Angle in radians

        self.cli.call_async(req)
        
        response.success = True
        response.message = 'Teleporting turtle to (5.5, 5.5)'
        
        self.get_logger().info(f'Sending response: "{response.message}"')
        return response

def main(args=None):
    rclpy.init(args=args)
    teleport_service = TeleportService()
    try:
        rclpy.spin(teleport_service)
    except KeyboardInterrupt:
        pass
    finally:
        teleport_service.destroy_node()


if __name__ == '__main__':
    main()
