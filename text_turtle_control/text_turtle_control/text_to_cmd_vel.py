import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import Twist


class TextToCmdVel(Node):
    def __init__(self):
        super().__init__('text_to_cmd_vel')

        self.subscription = self.create_subscription(
            String,
            'cmd_text',
            self.listener_callback,
            10
        )

        self.publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.get_logger().info("Node 'text_to_cmd_vel' started, waiting for commands...")

    def listener_callback(self, msg: String):
        command = msg.data.strip().lower()
        twist = Twist()

        if command == "move_forward":
            twist.linear.x = 1.0
            self.get_logger().info("Moving forward")
        elif command == "move_backward":
            twist.linear.x = -1.0
            self.get_logger().info("Moving backward")
        elif command == "turn_left":
            twist.angular.z = 1.5
            self.get_logger().info("Turning left")
        elif command == "turn_right":
            twist.angular.z = -1.5
            self.get_logger().info("Turning right")
        else:
            self.get_logger().warn(f"Unknown command: {command}")
            return

        self.publisher.publish(twist)

def main(args=None):
    rclpy.init(args=args)
    node = TextToCmdVel()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
