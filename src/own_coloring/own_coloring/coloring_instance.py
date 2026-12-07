# Define basic imports 
import rclpy
import numpy as np
from rclpy.node import Node
from collections import deque

# Import cam msgs
from data_msgs.msg import ImgSegMask, ImgBytes, ImgSemSeg
from sensor_msgs.msg import CompressedImage, Image

# Import image recoverer
import cv_bridge


# Define the topic to populate
PUB_TOPIC = 'colored_image_ins'
SUB_TOPIC = ['mask_YOLO', 'processed_data', 'sem_seg_YOLO']

# Define the msg types
PUB_MSG = Image
SUB_MSG = [ImgSegMask, ImgBytes, ImgSemSeg]


colors = [

    (255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0), (255, 0, 255),
    (0, 255, 255), (255, 128, 0), (128, 0, 255), (255, 192, 203), (128, 128, 128),
    (139, 0, 0), (0, 100, 0), (0, 0, 139), (255, 165, 0), (75, 0, 130),
    (220, 20, 60), (0, 128, 128), (128, 0, 0), (0, 128, 0), (0, 0, 128),
    (255, 99, 71), (255, 127, 80), (205, 92, 92), (240, 128, 128), (233, 150, 122),
    (250, 128, 114), (255, 160, 122), (255, 69, 0), (255, 140, 0), (255, 215, 0),
    (184, 134, 11), (218, 165, 32), (238, 232, 170), (189, 183, 107), (240, 230, 140),
    (154, 205, 50), (124, 252, 0), (127, 255, 0), (173, 255, 47), (85, 107, 47),
    (107, 142, 35), (0, 128, 0), (34, 139, 34), (0, 255, 127), (0, 250, 154),
    (144, 238, 144), (152, 251, 152), (143, 188, 143), (50, 205, 50), (0, 100, 0),
    (0, 139, 139), (32, 178, 170), (72, 209, 204), (64, 224, 208), (0, 206, 209),
    (95, 158, 160), (70, 130, 180), (100, 149, 237), (30, 144, 255), (0, 191, 255),
    (135, 206, 235), (135, 206, 250), (173, 216, 230), (176, 224, 230), (176, 196, 222),
    (65, 105, 225), (0, 0, 205), (25, 25, 112), (106, 90, 205), (123, 104, 238),
    (147, 112, 219), (138, 43, 226), (148, 0, 211), (153, 50, 204), (186, 85, 211),
    (221, 160, 221), (238, 130, 238), (255, 0, 255), (218, 112, 214), (199, 21, 133),
    (219, 112, 147), (255, 20, 147), (255, 105, 180), (255, 182, 193), (255, 192, 203),
    (210, 105, 30), (139, 69, 19), (160, 82, 45), (244, 164, 96), (210, 180, 140),
    (222, 184, 135), (245, 222, 179), (255, 228, 196), (255, 235, 205), (255, 248, 220),
    (255, 250, 205), (250, 250, 210), (255, 255, 224), (245, 245, 220), (245, 245, 245)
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


    
class OwnColoring(Node):

    def __init__(self):
        # Initialize node class
        super().__init__("own_coloring")

        # Define the bridge
        self.bridge = cv_bridge.CvBridge()

        # Set the  topic 
        self.get_logger().info(f'Reading from: ({SUB_TOPIC})') 
        self.get_logger().info(f'Publishing to: ({PUB_TOPIC})\n') 

        # Define buffer
        self.buffer =  Buffer(maxlen = 1000)


        # CREATE THE PUBLISHER
        self.publisher_ = self.create_publisher(msg_type =  PUB_MSG, 
                                                topic = PUB_TOPIC, qos_profile = 10
                                            )
        
        
        # CREATE THE SUBSCRIBERS
        self.subscriber_mask = self.create_subscription(msg_type = SUB_MSG[0], topic = SUB_TOPIC[0], 
                                                    callback = self.process_n_draw, qos_profile = 10
                                                )
        self.subscriber_img = self.create_subscription(msg_type = SUB_MSG[1], topic = SUB_TOPIC[1], 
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


    def paint_image(self, image:np.ndarray, masks:np.ndarray, seg_classes:np.ndarray)->np.ndarray:
        """  
            Function aimed to paint an image using black
            background

            Params:
                image(np.ndarray):
                    The image to paint
                masks(np.ndarray):
                    The masks to use (instances, h, w)
                seg_classes(int):
                    The class indices

            Returns:
                base_img(np.ndarray):
                    The painted img
        """

        # Get the amount of instances
        n = seg_classes.shape[0]

        # Paint over base img
        base_img = image.copy()

        # Iterate over masks
        for i in range(n):
            # Retrieve mask
            mask = masks[i]>0.5
            # Get color
            color = colors[seg_classes[i]]
            # Paint arr
            base_img[mask] = color

        return base_img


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

        
    def process_n_draw(self, msg:ImgSegMask)->None:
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
        # Rebuild img
        img_buffer, h, w, c, itype = img_data
        img = np.frombuffer(buffer = img_buffer, dtype = itype)
        img = img.reshape((h, w, c))
        self.get_logger().info(f'(coloring) Aspect of the recovered img:{img.shape}')

        # Rebuild mask and cls
        mask_buffer = msg.masks
        cls_buffer = msg.classes
        # Other params
        masktype = msg.dtype
        detections = msg.detections
        rows = msg.rows
        cols = msg.cols
        # Rebuilding
        seg_classes = np.frombuffer(buffer = cls_buffer, dtype = np.uint8)
        seg_classes = seg_classes.reshape(detections)
        self.get_logger().info(f'(coloring) Aspect of the recovered classes:{seg_classes.shape, seg_classes.dtype}')

        mask = np.frombuffer(buffer = mask_buffer, dtype = masktype)
        mask = mask.reshape((detections, rows, cols))
        self.get_logger().info(f'(coloring) Aspect of the recovered mask:{mask.shape, mask.dtype}')

        # Paint the image 
        colored_img = self.paint_image(img, mask, seg_classes)
        self.get_logger().info(f'(coloring) Aspect of the colored img:{colored_img.shape}')


        # Build Image 
        new_msg = self.build_message(img = colored_img, header = msg.header)

        # Publish data
        self.publisher_.publish(new_msg)
        self.get_logger().info(f'New msg published in ({PUB_TOPIC})\n') 
        


        

  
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
    coloring = OwnColoring()
    
    # Spin the node 
    rclpy.spin(coloring)
    
    
    # Handle node destruction -> spin process stops
    coloring.destroy_node()
    rclpy.shutdown()
        
        
if __name__ == '__main__':
    # Set the entry point for the file
    main()