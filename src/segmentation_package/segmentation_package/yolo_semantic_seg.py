import time
import rclpy
import cv_bridge
from rclpy.node import Node

# YOLO related
import numpy as np 
from ultralytics import YOLO


# Import the messages
from data_msgs.msg import ImgBytes, ImgSemSeg



# Define the topics
SUB_TOPIC = "/processed_data_cam_{i}"
PUB_TOPIC = "sem_seg_YOLO_cam_{i}"

# Define the msg types: to define pub msg
PUB_MSG = ImgSemSeg
SUB_MSG = ImgBytes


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
        super().__init__("yolo_semantic")

        # Define the bridge
        self.bridge = cv_bridge.CvBridge()

         # Retrieve camera
        self.declare_parameter('camera', 0)
        print(f"[YOLO] camera: {self.get_parameter('camera')}")
        print(f"[YOLO] camera: {self.get_parameter('camera').value}")
        print(f"[YOLO] camera: {str(self.get_parameter('camera').value)}")
        self.camera = str(self.get_parameter('camera').value)

        # Initialize the model
        self.model = YOLO("yolo26x-sem.pt")

        # Define topics
        self.pub_topic = PUB_TOPIC.format(i =  self.camera)
        self.sub_topic = SUB_TOPIC.format(i =  self.camera)
        
        # Create the publisher
        self.publisher = self.create_publisher(PUB_MSG, self.pub_topic, qos_profile = 10)

        # Create the subscriber
        self.create_subscription(SUB_MSG, self.sub_topic, self.get_n_segmentate_img, qos_profile = 10)



    def build_message(self, msg:ImgSemSeg = PUB_MSG, **kwargs)->ImgBytes:
        """
            Function aimed to populate a new msg 
            given kwargs
            
            Params:
                msg(ImgSemSeg):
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
        self.get_logger().info(f'NEW YOLO INFERENCE') 

        # Recover chain aspect from bytes list
        buffer = bytes(message.data)
        h = message.height
        w = message.width
        c = message.channels
        b_type = message.dtype
        header = message.header
        self.get_logger().info(f'(yolo) SUB DATA ({h, w, c}) --> type({b_type})')

        # Recover img from buffer --> using np 
        img_arr = np.frombuffer(buffer = buffer, dtype = b_type)
        img_arr = img_arr.reshape((h,w,c))
        self.get_logger().info(f'(yolo) RECOVERED IMG --> ({img_arr.shape})')

        # Feed YOLO
        result =  self.model(img_arr, retina_masks = True)[0]
        self.get_logger().info(f'(yolo) INFERENCE TIME ({result.speed["inference"]})ms\n')


        # Retrieve mask --> uint8
        # 1. Check existance
        semantic_mask = getattr(result, 'semantic_mask', None)
        if semantic_mask is None:
            self.get_logger().warn('(yolo) No semantic mask in the result')
            return
        mask =  semantic_mask.data.cpu().numpy()
        self.get_logger().info(f'(yolo) Shape of the mask ({mask.shape})')
     

        # Build message
        mask_message = self.build_message(
                msg = PUB_MSG, header = header,
                rows  = mask.shape[0], cols = mask.shape[1], dtype = str(mask.dtype), 
                mask = mask.tobytes()
        )
                
        self.get_logger().info(f'Masks msg built (rows, cols, dtype):{mask_message.rows, mask_message.cols, mask_message.dtype}\n') 
 
        # Publish data
        self.publisher.publish(mask_message)
        self.get_logger().info(f'New msg published in ({self.pub_topic})...\n\n\n') 
    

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
