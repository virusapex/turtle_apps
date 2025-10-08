import math
import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.node import Node
from rclpy.executors import MultiThreadedExecutor
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from turtle_interfaces.action import DrawShape


class DrawShapeActionServer(Node):
    """
    An action square that implements a logic of moving in a square
    """
    def __init__(self):
        super().__init__('draw_shape_action_server')
        self.get_logger().info('Starting DrawShape action server...')

        self.cmd_vel_publisher = self.create_publisher(Twist, 'turtle1/cmd_vel', 10)
        self.pose_subscriber = self.create_subscription(
            Pose,
            '/turtle1/pose',
            self.pose_callback,
            10
        )

        # Create the action server
        # 'execute_callback' is where the main work happens
        # 'goal_callback' decides if we should accept a new goal
        # 'handle_cancel_callback' handles cancellation requests
        self._action_server = ActionServer(
            self,
            DrawShape,
            'draw_shape',
            execute_callback=self.execute_callback,
            goal_callback=self.goal_callback,
            cancel_callback=self.handle_cancel_callback)
        
    def pose_callback(self, msg):
        """Callback to update the current pose of the turtle."""
        self.current_pose = msg

    def normalize_angle(self, angle):
        """Normalize an angle to be between -pi and pi."""
        angle = angle % (2 * math.pi)
        if angle > math.pi:
            angle -= 2 * math.pi
        elif angle < -math.pi:
            angle += 2 * math.pi
        return angle

    def goal_callback(self, goal_request):
        """Accept or reject a client request to begin an action."""
        self.get_logger().info('Received goal request')
        return GoalResponse.ACCEPT

    def handle_cancel_callback(self, goal_handle):
        """Accept or reject a client request to cancel an action."""
        self.get_logger().info('Received cancel request')
        return CancelResponse.ACCEPT

    def execute_callback(self, goal_handle):
        """Execute the main goal logic."""
        self.get_logger().info('Executing goal...')
        
        feedback_msg = DrawShape.Feedback()
        
        # Draw a square
        if goal_handle.request.shape_type == 0:
            for i in range(4):
                # Check for cancellation
                if goal_handle.is_cancel_requested:
                    goal_handle.canceled()
                    self.get_logger().info('Goal canceled')
                    result = DrawShape.Result()
                    result.success = False
                    result.message = 'Goal was canceled by the client.'
                    return result

                # --- Move forward ---
                start_x = self.current_pose.x
                start_y = self.current_pose.y
                target_distance = goal_handle.request.side_length

                # Create a rate object to control the loop frequency (30 Hz)
                rate = self.create_rate(30)

                while rclpy.ok():
                    # Check for cancellation frequently
                    if goal_handle.is_cancel_requested:
                        self._stop_turtle()
                        goal_handle.canceled()
                        self.get_logger().info('Goal canceled during movement')
                        result = DrawShape.Result()
                        result.success = False
                        result.message = 'Goal was canceled by the client.'
                        return result
                    
                    # Calculate distance traveled
                    distance = math.sqrt((self.current_pose.x - start_x)**2 + 
                                        (self.current_pose.y - start_y)**2)

                    if distance < target_distance:
                        # Keep moving
                        twist = Twist()
                        twist.linear.x = 1.0 # Move at a constant speed
                        self.cmd_vel_publisher.publish(twist)
                        
                        # Publish Real-time Feedback
                        feedback_msg.current_side = i + 1
                        feedback_msg.percent_complete = (f'Progress on side {i+1}: '
                                                f'{distance:.2f}/{target_distance:.2f}m')
                        goal_handle.publish_feedback(feedback_msg)
                        
                        rate.sleep() # Sleep to maintain the loop rate
                    else:
                        # Reached target distance
                        break

                # Stop the turtle
                twist = Twist()
                twist.linear.x = 0.0
                twist.angular.z = 0.0
                self.cmd_vel_publisher.publish(twist)

                start_theta = self.current_pose.theta
                target_angle = math.pi / 2  # 90 degrees in radians

                while rclpy.ok():
                    if goal_handle.is_cancel_requested:
                        self._stop_turtle()
                        goal_handle.canceled()
                        self.get_logger().info('Goal canceled during turn')
                        result = DrawShape.Result()
                        result.success = False
                        result.message = 'Goal was canceled by the client.'
                        return result
                    
                    # Calculate angle turned, handling wrap-around
                    angle_turned = self.normalize_angle(self.current_pose.theta - start_theta)

                    if abs(angle_turned) < target_angle:
                        # Keep turning
                        twist = Twist()
                        twist.angular.z = 0.5 # Turn at a constant speed
                        self.cmd_vel_publisher.publish(twist)

                        # --- Publish Real-time Feedback ---
                        feedback_msg.percent_complete = (f'Turning on side {i+1}, '
                                                f'angle: {math.degrees(angle_turned):.1f}/{90.0} deg')
                        goal_handle.publish_feedback(feedback_msg)

                        rate.sleep()
                    else:
                        # Reached target angle
                        break

                # Stop the turtle
                twist = Twist()
                twist.linear.x = 0.0
                twist.angular.z = 0.0
                self.cmd_vel_publisher.publish(twist)

                # --- Publish Milestone Feedback ---
                feedback_msg.percent_complete = f'Completed side {i + 1} of 4'
                goal_handle.publish_feedback(feedback_msg)
                self.get_logger().info(f'Feedback: {feedback_msg.percent_complete}')

        goal_handle.succeed()
        
        # Populate the result message
        result = DrawShape.Result()
        result.success = True
        result.message = 'Successfully drew the shape.'
        self.get_logger().info(f'Returning result: {result.message}')
        return result

def main(args=None):
    rclpy.init(args=args)
    draw_shape_server = DrawShapeActionServer()
    executor = MultiThreadedExecutor()
    try:
        rclpy.spin(draw_shape_server, executor=executor)
    except KeyboardInterrupt:
        pass
    finally:
        draw_shape_server.destroy_node()


if __name__ == '__main__':
    main()
