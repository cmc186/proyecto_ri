# Define basic imports 
import rclpy
import numpy as np
from rclpy.node import Node
from collections import deque

# Import cam msgs
from data_msgs.msg import ImgSemSeg, ImgBytes
from sensor_msgs.msg import Image

# Import image recoverer
import cv_bridge


# Define the topic to populate
PUB_TOPIC = 'colored_image_sem_cam_{i}'
SUB_TOPIC = ['sem_seg_YOLO_cam_{i}', "processed_data_cam_{i}"]

# Define the msg types
PUB_MSG = Image
SUB_MSG = [ImgSemSeg, ImgBytes]

colors = [
    (128, 64, 128),   # 0 road
    (232, 35, 244),   # 1 sidewalk
    (70, 70, 70),     # 2 building
    (156, 102, 102),  # 3 wall
    (153, 153, 190),  # 4 fence
    (0, 153, 153),    # 5 pole
    (30, 170, 250),   # 6 traffic light
    (0, 220, 220),    # 7 traffic sign
    (35, 142, 107),   # 8 vegetation
    (152, 251, 152),  # 9 terrain
    (180, 130, 70),   # 10 sky
    (60, 20, 220),    # 11 person
    (0, 0, 255),      # 12 rider
    (142, 0, 0),      # 13 car
    (70, 0, 0),       # 14 truck
    (100, 60, 0),     # 15 bus
    (100, 80, 0),     # 16 train
    (230, 0, 0),      # 17 motorcycle
    (32, 11, 119)     # 18 bicycle
]

class Buffer():

    def __init__(self, maxlen:int, delta:int = 4*10e9):

        # Define maxlen
        self.maxlen = maxlen
        # Define images dict
        self.images = {}
        # Define max delta (ns)
        self.delta = delta

    def add(self, ts:int, data:object)->None:


        # Check expired keys
        keys = [key for key in self.images if (ts - key) > self.delta]

        # Delete expired keys
        for key in keys:
            del self.images[key]

        # Add new entrance in ict
        self.images[ts] = data

        # Remove due to overload
        while len(self.images)>self.maxlen:
            oldest = min(self.images)
            del self.images[oldest]
    
    
    def get(self, ts:int)->None:
        return self.images.get(ts)
  
class Coloring(Node):

    def __init__(self):
        # Initialize node class
        super().__init__("coloring")

        # Define the bridge
        self.bridge = cv_bridge.CvBridge()

        # Retrieve camera
        self.declare_parameter('camera', 0)
        self.camera = str(self.get_parameter('camera').value)

        # Set the  topic 
        self.pub_topic = PUB_TOPIC.format(i = self.camera)
        self.sub_topic = [topic.format(i = self.camera) for topic in SUB_TOPIC]

        # Log the topics
        self.get_logger().info(f'Reading from: ({self.sub_topic})') 
        self.get_logger().info(f'Publishing to: ({self.pub_topic})\n') 

        # Define buffer
        self.buffer =  Buffer(maxlen = 10000)


        # CREATE THE PUBLISHER
        self.publisher_ = self.create_publisher(msg_type =  PUB_MSG, 
                                                topic = self.pub_topic, qos_profile = 10
                                            )
        
        
        # CREATE THE SUBSCRIBERS
        self.subscriber_mask = self.create_subscription(msg_type = SUB_MSG[0], topic =  self.sub_topic[0], 
                                                    callback = self.process_n_draw, qos_profile = 10
                                                )
        self.subscriber_img = self.create_subscription(msg_type = SUB_MSG[1], topic = self.sub_topic[1], 
                                                        callback = self.populate_buffer, qos_profile = 10
                                                    )
        


    def populate_buffer(self, msg:ImgBytes):
        """  
            Function aimed to populate img
            buffer

            Params:
                msg(ImgBytes):
                    The buffered img
        
        """


        # Retrieve header
        seconds_stamp = msg.header.stamp.sec * 10e9
        ms_stamp = msg.header.stamp.nanosec
        key = seconds_stamp +  ms_stamp
        # Retrieve img
        img = msg.data
        h = msg.height
        w = msg.width
        c = msg.channels
        itype = msg.dtype

        # Add to the buffer
        self.buffer.add(ts = key, data = (img, h, w, c, itype))


    def paint_image(self,mask:np.ndarray)->np.ndarray:
        """  
            Function aimed to paint an image using black
            background

            Params:
        
                mask(np.ndarray):
                    The masks to use (h, w) -> already painted

            Returns:
                base_img(np.ndarray):
                    The painted img
        """
        # Define colored mask
        colored_mask = np.array(colors, dtype = np.uint8)[mask]
    
        return colored_mask


    def build_message(self, img:np.ndarray, header)->Image:
            """
                Function compoaimed to populate a new msg 
                given kwargs
                
                Params:
                    img(np.ndarray):
                        The image to include
                    header(object):
                        The header to include
                Returns:
                    populated_msg(object):
                        The populated msg
            
            """

            # Define msg
            msg = self.bridge.cv2_to_imgmsg(
                img,
                encoding='bgr8'
        )
            # Set header
            msg.header = header

            return msg

        
    def process_n_draw(self, msg:ImgSemSeg)->None:
        """  
            Function aimed to color and image
            using its mask
            
            Params:
                msg(ImgSegMask):
                    The mask for a given img
  
        """

        # Retrieve header
        key = msg.header.stamp.sec*10e9 + msg.header.stamp.nanosec

        # Look for img in buffer
        img_data = self.buffer.get(ts = key)
        if img_data is None:
            return
        # Rebuild img -> from processed data
        img_buffer, h, w, c, itype = img_data
        img = np.frombuffer(buffer = img_buffer, dtype = itype)
        img = img.reshape((h, w, c))
        self.get_logger().info(f'(coloring) Aspect of the recovered img:{img.shape}')

        # Rebuild mask and cls
        mask_buffer = msg.mask
        # Other params
        masktype = msg.dtype
        rows = msg.rows
        cols = msg.cols
        # Rebuilding
        mask = np.frombuffer(buffer = mask_buffer, dtype = masktype)
        mask = mask.reshape((rows, cols))
        self.get_logger().info(f'(coloring) Aspect of the recovered mask:{mask.shape, mask.dtype}')

        # Paint the image 
        colored_img = self.paint_image(mask)
        self.get_logger().info(f'(coloring) Aspect of the colored img:{colored_img.shape}')


        # Build Image 
        new_msg = self.build_message(img = colored_img, header = msg.header)

        # Publish data
        self.publisher_.publish(new_msg)
        self.get_logger().info(f'New msg published in ({self.pub_topic})\n') 
        

  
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
    
    
    # Create the coloring node
    coloring = Coloring()
    
    # Spin the node 
    rclpy.spin(coloring)
    
    
    # Handle node destruction -> spin process stops
    coloring.destroy_node()
    rclpy.shutdown()
        
        
if __name__ == '__main__':
    # Set the entry point for the file
    main()
