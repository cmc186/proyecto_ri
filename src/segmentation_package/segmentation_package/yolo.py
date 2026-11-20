import time
import rclpy
import cv_bridge
from rclpy.node import Node

# YOLO related
import numpy as np 
from ultralytics import YOLO


# Import the messages
from data_msgs.msg import ImgBytes



# Define the topics
SUB_TOPIC = "/processed_data"
PUB_TOPIC = "/segmentation_YOLO"

# Define the msg types: to define pub msg
PUB_MSG = ImgBytes
SUB_MSG = ImgSeg


class UltralyticsNode(Node):
    """
        Class aimed to run YOLO detection on ROS2 image 
        messages.
    """

    def __init__(self):
        """
            Initialize the ROS2 node, model, and image interfaces.
        """
        # Initialize ultralytics
        super().__init__("ultralytics")

        # Define the bridge
        self.bridge = cv_bridge.CvBridge()

        # Initialize the model
        self.model = YOLO("yolo26m-seg.pt")

        # Create the subscriber 
        self.publisher = self.create_publisher(PUB_MSG, PUB_TOPIC, qos_profile = 10)
        # Create the publisher
        self.create_subscription(SUB_MSG, SUB_TOPIC, self.get_n_segmentate_img, qos_profile = 10)



    def build_message(self, msg:ImgSeg = PUB_MSG, **kwargs)->ImgBytes:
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

    def get_n_segmentate_img(self, message:ImgBytes)->None:
        """
        
            Function aimed to debuffer data recieved from 
            SUB_TOPIC, segmentate it using YOLO and publish it 
            to the PUB_TOPIC

            Params:
                message(ImgBytes):
                    The received message from the SUB_TOPIC

            Returns:
                None:
                    No value is returned
        
        """

        # Extract fields from the msg
        # Recover chain aspect from bytes list
        buffer = b''.join(message.data)
        h = message.height
        w = message.width
        c = message.channels
        b_type = message.dtype
        self.get_logger().info(f'(yolo) SUB DATA ({h, w, c}) --> type({b_type})')

        # Recover img from buffer --> using np 
        img_arr = np.frombuffer(buffer = buffer, dtype = b_type)
        img_arr = img_arr.reshape((h,w,c))
        self.get_logger().info(f'(yolo) RECOVERED IMG --> ({img_arr.shape})')

        # Feed YOLO
        start = time.time()
        result =  self.model(img_arr)
        end = time.time() - start
        self.get_logger().info(f'(yolo) INFERENCE TIME ({end})s\n')

        
        # Retrieve masks --> float32
        masks = result.masks.data.cpu().numpy()
        self.get_logger().info(f'(yolo) Shape of the mask ({masks.shape})s\n')

        # Retrieve boxes --> uint8
        bounding_boxes = result.boxes.xyxy.cpu().numpy()
        self.get_logger().info(f'(yolo) Shape of the bb ({bounding_boxes.shape})s\n')

        # Retrieve detections classes --> uint8
        detected_classes = np.astype(result.boxes.cls.cpu.numpy(), np.uint8)
        self.get_logger().info(f'(yolo) Show the detected classes ({detected_classes})s\n')

        # Build new message
        new_msg = self.build_message(msg = PUB_MSG,)
        #self.get_logger().info(f'New msg built({}))

    
        # Publish data
        self.publisher_.publish(new_msg)
        self.get_logger().info(f'New msg published...\n') 



def main(args=None):
    """
        Start the ROS2 node
    """

    # Initialize the context
    rclpy.init(args=args)

    # Initializy Ultralytics node
    node = UltralyticsNode()
    rclpy.spin(node)

    # Destroy the node
    node.destroy_node()
    rclpy.shutdown()

if __name__ == "__main__":
    main()