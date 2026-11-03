# Define basic imports 
import rclpy
from rclpy.node import Node

# Import msg types
from data_msgs.msg import TestData
from std_msgs.msg import String


# Define the topic to populate
PUB_TOPIC = 'processed_data'
SUB_TOPIC = 'origin_data'

# Define the msg types
PUB_MSG = TestData
SUB_MSG = TestData


class DataPubSUb(Node):

    def __init__(self):
        # Initialize node class
        super().__init__("data_pubsub")
        
        # CREATE THE PUBLISHER
        self.publisher_ = self.create_publisher(msg_type =  PUB_MSG, 
                                                topic = PUB_TOPIC, qos_profile = 10
                                            )
        
        
        # CREATE THE SUBSCRIBER
        self.subscriber_ = self.create_subscription(msg_type = SUB_MSG, topic = SUB_TOPIC, 
                                                    callback = self.acquire_n_publish_data, qos_profile = 10
                                                )
        
        
        
    def preprocess_data(self, data:object)->object:
        """  
            Function aimed to handle data preprocessing
            
            Params:
                data(object):
                    The input data
                
            Returns:
                mod_data(object):
                    Processed data
        """
        
        # Include data processing
        return data
        
    def build_message(self, msg:object = SUB_MSG, **kwargs)->object:
        """
            Function aimed to populate a new msg 
            given kwargs
            
            Params:
                msg(object):
                    The message type
            Returns:
                populated_msg(object):
                    The populated msg
        
        """
        # Apply field population
        return msg(**kwargs)

    
    def acquire_n_publish_data(self, msg:object)->None:
        """  
            Function aimed to acquire data read from
            SUB_TOPIC and send it to PUB_TOPIC
            
            Params:
                msg(object):
                    The data read from the topic
            Returns:
                None:
                    No value is returned

        """
        # Log read data
        self.get_logger().info(f'Data Read: ({msg})') 
        
        
        # Preprocess data
        data =  msg.test_num if hasattr(msg, 'test_num') else msg
        data = self.preprocess_data(data = data)
        self.get_logger().info(f'Data Preprocesed: ({data})') 

        
        # Build new message
        new_msg = self.build_message(test_num = data)
        self.get_logger().info(f'New msg built: ({new_msg})') 

        
        # Publish data
        self.publisher_.publish(new_msg)
        self.get_logger().info(f'New msg published: ({new_msg})') 

        
              
    
    
  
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