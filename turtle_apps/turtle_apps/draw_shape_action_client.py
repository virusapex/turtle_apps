import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from turtle_interfaces.action import DrawShape


class DrawShapeActionClient(Node):
    """
    An action client to send a goal of drawing a square
    """
    def __init__(self):
        super().__init__('draw_shape_action_client')
        self._action_client = ActionClient(
            self, 
            DrawShape, 
            'draw_shape'
        )

    def send_goal(self, shape_type, side_length):
        self.get_logger().info('Waiting for action server...')
        self._action_client.wait_for_server()

        goal_msg = DrawShape.Goal()
        goal_msg.shape_type = shape_type
        goal_msg.side_length = side_length

        self.get_logger().info(f'Sending goal: Draw a {shape_type} with side length {side_length}')

        # Send the goal and register callbacks
        self._send_goal_future = self._action_client.send_goal_async(
            goal_msg, 
            feedback_callback=self.feedback_callback)

        self._send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().info('Goal rejected :(')
            return

        self.get_logger().info('Goal accepted :)')

        self._get_result_future = goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.get_result_callback)

    def feedback_callback(self, feedback_msg):
        feedback = feedback_msg.feedback
        self.get_logger().info(f'Received feedback: {feedback.percent_complete}')

    def get_result_callback(self, future):
        result = future.result().result
        self.get_logger().info(f'Result: {result.message}')
        self.get_logger().info('Shutting down.')
        rclpy.shutdown()

def main(args=None):
    
    rclpy.init(args=args)
    action_client = DrawShapeActionClient()
    try:
        action_client.send_goal(shape_type=0, side_length=2.0)
        rclpy.spin(action_client)
    except KeyboardInterrupt:
        pass
    finally:
        action_client.destroy_node()


if __name__ == '__main__':
    main()
    