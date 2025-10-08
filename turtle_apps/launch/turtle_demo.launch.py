from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    """Generates the launch description for our turtle demo."""
    return LaunchDescription([
        Node(
            package='turtlesim',
            executable='turtlesim_node',
            name='sim',
            output='screen', # log, /dev/null, file
            emulate_tty=True # Coloring 
        ),
        
        Node(
            package='turtle_apps',
            executable='teleport_service_server',
            name='teleport_server',
            output='screen'
        ),

        Node(
            package='turtle_apps',
            executable='draw_shape_action_server',
            name='draw_shape_server',
            output='screen'
        ),

        Node(
            package='turtle_apps',
            executable='dynamic_parameter',
            name='turtle_disco',
            output='screen',
            parameters=[{"published_text": "launch"},
                        {"timer_period": 0.5}]
        )
    ])
