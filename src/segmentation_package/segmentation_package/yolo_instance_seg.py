import time
import rclpy
import cv_bridge
from rclpy.node import Node

# YOLO related
import numpy as np 
from ultralytics import YOLO


# Import the messages
from data_msgs.msg import ImgBytes, ImgSegBB, ImgSegMask



# Define the topics
# SUB_TOPIC = "/processed_data"
SUB_TOPIC = "/processed_data_cam_{i}"
PUB_TOPIC = ["bb_YOLO", "mask_YOLO"] 

# Define the msg types: to define pub msg
PUB_MSG = [ImgSegBB, ImgSegMask]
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
        super().__init__("yolo_instance")

        # Define the bridge
        self.bridge = cv_bridge.CvBridge()
        self.declare_parameter('camera', 0)
        self.camera = str(self.get_parameter('camera').value)
        self.sub_topic = SUB_TOPIC.format(i =  self.camera)

        # Initialize the model
        self.model = YOLO("yolo26m-seg.pt")
        # self.model = YOLO("yolo26x-sem.pt")

        # Create the publishers 
        self.publisher_bb = self.create_publisher(PUB_MSG[0], PUB_TOPIC[0], qos_profile = 10)
        self.publisher_mask = self.create_publisher(PUB_MSG[1], PUB_TOPIC[1], qos_profile = 10)

        # Create the subscriber
        self.create_subscription(SUB_MSG, self.sub_topic, self.get_n_segmentate_img, qos_profile = 10)



    def build_message(self, msg:list[ImgSegBB, ImgSegMask] = PUB_MSG, **kwargs)->ImgBytes:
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
        
        self.get_logger().info(f'(yolo) INFERENCE TIME ({result.speed['inference']})ms\n')

        # Check inference
        if len(result.boxes) == 0:
            self.get_logger().info("No detections\n\n\n")
            return



        # Retrieve detections classes --> uint8
        detected_classes = result.boxes.cls.cpu().numpy().astype(np.uint8)
        self.get_logger().info(f'(yolo) Show the detected classes ({detected_classes})')
        
        # Retrieve masks --> uint8
        masks = result.masks.data.cpu().numpy()
        self.get_logger().info(f'(yolo) Shape of the mask ({masks.shape})')

        # Retrieve boxes --> float32
        bounding_boxes = result.boxes.xyxy.cpu().numpy()
        self.get_logger().info(f'(yolo) Shape of the bb ({bounding_boxes.shape})\n')

        # Build new messages
        bb_message = self.build_message(
                msg = PUB_MSG[0], detections = len(detected_classes), header = header, 
                rows = bounding_boxes.shape[1], dtype = str(bounding_boxes.dtype),
                bb = bounding_boxes.tobytes(), classes = detected_classes.tobytes()
        )
                                
        self.get_logger().info(f'BB msg built (rows, cols, detections):{bb_message.rows, bb_message.detections}') 
        
        
        mask_message = self.build_message(
                msg = PUB_MSG[1], detections = len(detected_classes), header = header,
                rows  = masks.shape[1], cols = masks.shape[2], dtype = str(masks.dtype), 
                masks = masks.tobytes(), classes = detected_classes.tobytes()
        )
                
        self.get_logger().info(f'Masks msg built (rows, cols, detections):{mask_message.rows, mask_message.cols, mask_message.detections}\n') 
 
        # Publish data
        self.publisher_bb.publish(bb_message)
        self.get_logger().info(f'New msg published in ({PUB_TOPIC[0]})...') 
        self.publisher_mask.publish(mask_message)
        self.get_logger().info(f'New msg published in ({PUB_TOPIC[1]})...\n\n\n') 
    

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
