import rclpy
import time
from rclpy.node import Node
from rclpy.executors import MultiThreadedExecutor, SingleThreadedExecutor
from rclpy.callback_groups import ReentrantCallbackGroup

from geometry_msgs.msg import Twist
from std_msgs.msg import String


class TurtleControllerNode(Node):
    def __init__(self):
        super().__init__('turtle_controller_node')

        self.declare_parameter('executor_type', 'single')

        self.group = ReentrantCallbackGroup()

        self.cmd_vel_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10, callback_group=self.group)
        self.timer = self.create_timer(0.1, self.move_turtle_callback, callback_group=self.group)
        self.subscription = self.create_subscription(
            String,
            '/start_long_task',
            self.long_task_callback,
            1,
            callback_group=self.group
        )
        self.rate = self.create_rate(0.5, self.get_clock())

        self.get_logger().info('Turtle Controller Node has been started.')

    def move_turtle_callback(self):
        """Callback to move the turtle in a circle."""
        msg = Twist()
        msg.linear.x = 1.0
        msg.angular.z = 1.0
        self.cmd_vel_pub.publish(msg)
        self.get_logger().info('Publishing velocity command...', throttle_duration_sec=1.0)

    def long_task_callback(self, msg: String):
        """Callback that simulates a long, blocking computation."""
        if msg.data == 'start_work':
            count = 0
            self.get_logger().warning('STARTING a long, blocking task...')
            while rclpy.ok() and count != 4:
                # In a real robot, this could be image processing, path planning, etc.
                time.sleep(2)
                self.get_logger().warning(f'Counting...{count}')
                count += 1
            self.get_logger().warning('FINISHED the long task.')


def main(args=None):
    rclpy.init(args=args)

    turtle_controller_node = TurtleControllerNode()

    executor_type = turtle_controller_node.get_parameter('executor_type').value
    if executor_type == 'multi':
        executor = MultiThreadedExecutor(num_threads=4)
        turtle_controller_node.get_logger().info('Using MultiThreadedExecutor')
    else:
        executor = SingleThreadedExecutor()
        turtle_controller_node.get_logger().info('Using SingleThreadedExecutor')
    # executor.add_node(turtle_controller_node)

    try:
        rclpy.spin(turtle_controller_node, executor=executor)
    except KeyboardInterrupt:
        turtle_controller_node.get_logger().info('KeyboardInterrupt, shutting down.')
    finally:
        executor.shutdown()
        turtle_controller_node.destroy_node()


if __name__ == '__main__':
    main()
