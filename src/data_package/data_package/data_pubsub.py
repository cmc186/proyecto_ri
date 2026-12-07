# Define basic imports 
import yaml
import rclpy
import numpy as np
import cv2 as cv
from rclpy.node import Node

# Import cam msgs
from data_msgs.msg import ImgBytes
from sensor_msgs.msg import Image

# Import image recoverer
import cv_bridge


# Define the topic to populate
PUB_TOPIC = 'processed_data_cam_{i}'
SUB_TOPIC = "/raw_image_pipeline/cam{i}/color/image"



# Define the msg types
PUB_MSG = ImgBytes
SUB_MSG = Image


class DataPubSUb(Node):

    def __init__(self):
        # Initialize node class
        super().__init__("data_pubsub")

        # Define the bridge
        self.bridge = cv_bridge.CvBridge()

        # Set the  topic 
        self.declare_parameter('camera', 0)
        self.camera = str(self.get_parameter('camera').value)
        self.sub_topic = SUB_TOPIC.format(i = self.camera)
        self.pub_topic = PUB_TOPIC.format(i = self.camera)
        self.get_logger().info(f'Reading from: ({self.sub_topic})') 
        self.get_logger().info(f'Publishing to: ({self.pub_topic})\n') 

        # Retrieve the correction yaml and maps
        self.correction = self.get_correction_yaml(camera = self.camera)
        self.get_correction_maps()

        # CREATE THE PUBLISHER
        self.publisher_ = self.create_publisher(msg_type =  PUB_MSG, 
                                                topic = self.pub_topic, qos_profile = 10
                                            )
        
        
        # CREATE THE SUBSCRIBER
        self.subscriber_ = self.create_subscription(msg_type = SUB_MSG, topic = self.sub_topic, 
                                                    callback = self.acquire_n_publish_data, qos_profile = 10
                                                )
        


    def get_correction_yaml(self, camera:str)->dict:
        """ 
            Function aimed to provide the fisheye
            correction params for a given camera

            Params:
                camera(str):
                    The camera to correct
            Returns:
                dict():
                    The correction params dict 

        """

        # Load yaml file
        path = f"src/data_package/data_package/distorsion_yaml/cam{camera}.yaml"        
        with open(path, 'r') as file:
            loaded_data = yaml.safe_load(file)

        # Show loaded data
        self.get_logger().info(f'Correction data acquired for cam ({camera})')
        return loaded_data

    def get_correction_maps(self)->tuple[np.ndarray]:
        """  
            Function aimed to build fisheye
            correction maps

            Returns:    
                A tuple of:
                    - map_1(np.ndarray):
                        The mapping of cols fish-pinhole
                    - map_2(np.ndarray):
                        The mapping of rows fish-pinhole
        """

        # Load correction info 
        loaded_data = self.correction

        # Getting params (K, D, R, P, shape)
        K = np.array(loaded_data["camera_matrix"]["data"], dtype = np.float64).reshape(3,3)
        self.get_logger().info(f'(correction) Retrieved K ({K.shape})')

        D = np.array(loaded_data["distortion_coefficients"]["data"], dtype = np.float64).reshape(4, 1)
        self.get_logger().info(f'(correction) Retrieved D ({D.shape})')

        R = np.array(loaded_data["rectification_matrix"]["data"]).reshape(3,3)
        self.get_logger().info(f'(correction) Retrieved R ({R.shape})')

        P = np.array(loaded_data["projection_matrix"]["data"]).reshape(3, 4)
        self.get_logger().info(f'(correction) Retrieved P ({P.shape})')

        size  = (loaded_data["image_width"], loaded_data["image_height"])
        self.get_logger().info(f'(correction) Retrieved size ({size})')

        # Conducting mapping
        map1, map2 = cv.fisheye.initUndistortRectifyMap(
            K = K, D = D, R = R, P = P, size = size, m1type =  cv.CV_16SC2)
        self.get_logger().info(f'(correction) Conducted mapping!')

        # Store mapping
        self.map1 = map1
        self.map2 = map2


    def correct_img(self, data:np.ndarray)->np.ndarray:
        """  
            Function aimed to correct the fisheye effect
            from a given image

            Params:
                data(np.ndarray):
                    The img to correct
            Returns:
                pinhole_image(np.ndarray):
                    Array representing the corrected
                    image
        """

        # Conducting remapping
        interpolation = cv.INTER_LINEAR
        pinhole_image = cv.remap(src = data, map1 = self.map1, map2 = self.map2, interpolation = interpolation)
        self.get_logger().info(f'(correction) Conducted conversion!')

        return pinhole_image

    def preprocess_data(self, msg:Image)->tuple[np.ndarray, int, int, int]:
        """  
            Function aimed to retrieve array  representing
            img from data buffer
            
            Params:
                msg(Image):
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
        pp_data = self.bridge.imgmsg_to_cv2(msg, desired_encoding='passthrough')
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

    
    def acquire_n_publish_data(self, msg:Image)->None:
        """  
            Function aimed to acquire data read from
            SUB_TOPIC and send it to PUB_TOPIC
            
            Params:
                msg(Image):
                    The msg acquired from the topic
            Returns:
                None:
                    No value is returned

        """
        # Log read data
        self.get_logger().info(f'Data Read Size: ({len(msg.data)})')
        
        # Retrieve array from buffer
        data, _,_,_  = self.preprocess_data(msg = msg)
        data = self.correct_img(data = data)
        h, w, c = data.shape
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