from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    # Declare the launch argument for executor type
    executor_type_arg = DeclareLaunchArgument(
        'executor_type',
        default_value='single',
        description='Type of executor to use: "single" or "multi"'
    )

    # Node for the turtlesim simulator
    turtlesim_node = Node(
        package='turtlesim',
        executable='turtlesim_node',
        name='sim'
    )

    # Our custom turtle controller node
    turtle_controller_node = Node(
        package='turtle_executor_demo',
        executable='turtle_controller',
        name='turtle_controller_node',
        parameters=[{'executor_type': LaunchConfiguration('executor_type')}]
    )

    return LaunchDescription([
        executor_type_arg,
        turtlesim_node,
        turtle_controller_node
    ])