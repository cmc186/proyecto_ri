# Define basic imports 
import rclpy
import numpy as np
from rclpy.node import Node

# Import cam msgs
from data_msgs.msg import ImgBytes
from sensor_msgs.msg import CompressedImage

# Import image recoverer
import cv_bridge


# Define the topic to populate
PUB_TOPIC = 'processed_data'
SUB_TOPIC = 'alphasense_driver_ros/cam{i}/debayered/image/compressed'

# Define the msg types
PUB_MSG = ImgBytes
SUB_MSG = CompressedImage


class DataPubSUb(Node):

    def __init__(self):
        # Initialize node class
        super().__init__("data_pubsub")

        # Define the bridge
        self.bridge = cv_bridge.CvBridge()

        # Set the  topic 
        self.declare_parameter('camera', 0)
        self.sub_topic = SUB_TOPIC.format(i = str(self.get_parameter('camera').value))
        self.get_logger().info(f'Reading from: ({self.sub_topic})') 
        self.get_logger().info(f'Publishing to: ({PUB_TOPIC})\n') 

        # CREATE THE PUBLISHER
        self.publisher_ = self.create_publisher(msg_type =  PUB_MSG, 
                                                topic = PUB_TOPIC, qos_profile = 10
                                            )
        
        
        # CREATE THE SUBSCRIBER
        self.subscriber_ = self.create_subscription(msg_type = SUB_MSG, topic = self.sub_topic, 
                                                    callback = self.acquire_n_publish_data, qos_profile = 10
                                                )
        
        
        
    def preprocess_data(self, msg:CompressedImage)->tuple[np.ndarray, int, int, int]:
        """  
            Function aimed to retrieve array  representing
            img from data buffer
            
            Params:
                msg(CompressedImage):
                    The input msg
  
            Returns:
                A tuple of:
                    data(np.ndarray):
                        Recovered img as an array
                    height(int):
                        The image height
                    width(int):
                        The image width
                    channels(int):
                        The image channel
        """
        
        # Include data processing -> buffer to array representing img
        pp_data = self.bridge.compressed_imgmsg_to_cv2(msg)
        return pp_data, *pp_data.shape
        
    def build_message(self, msg:ImgBytes = PUB_MSG, **kwargs)->ImgBytes:
        """
            Function aimed to populate a new msg 
            given kwargs
            
            Params:
                msg(ImgBytes):
                    The empty message to populate
            Returns:
                populated_msg(object):
                    The populated msg
        
        """
        # Apply field population
        return msg(**kwargs)

    
    def acquire_n_publish_data(self, msg:CompressedImage)->None:
        """  
            Function aimed to acquire data read from
            SUB_TOPIC and send it to PUB_TOPIC
            
            Params:
                msg(CompressedImage):
                    The msg acquired from the topic
            Returns:
                None:
                    No value is returned

        """
        # Log read data
        self.get_logger().info(f'Data Read Size: ({len(msg.data)})')
        
        # Retrieve array from buffer
        data, h, w, c  = self.preprocess_data(msg = msg)
        self.get_logger().info(f'Data Converted: {data.shape, type(data)}') 

        # Header info 
        self.get_logger().info(f'Header aspect: {msg.header}')
        # Build new message
        new_msg = self.build_message(header = msg.header, msg = PUB_MSG, data = data.tobytes(), 
                                    height = h, width = w, channels = c, dtype = str(data.dtype))
        self.get_logger().info(f'New msg built({new_msg.height, new_msg.width, new_msg.channels}): {new_msg.dtype}:{new_msg.data[:10]})') 

    
        # Publish data
        self.publisher_.publish(new_msg)
        self.get_logger().info(f'New msg published...\n') 

        
              
    
    
  
def main(args:object = None)->None:
    """ 
        Function aimed to work as the entrypoint
        
        Params:
            args(object):
                The rclpy initialization args
        
        Returns:
            None:
                No value is returned
    
    """
    
    # Initialize the  context
    rclpy.init(args = args)
    
    
    # Create the pubsub
    pubsub = DataPubSUb()
    
    # Spin the node 
    rclpy.spin(pubsub)
    
    
    # Handle node destruction -> spin process stops
    pubsub.destroy_node()
    rclpy.shutdown()
        
        
if __name__ == '__main__':
    # Set the entry point for the file
    main()