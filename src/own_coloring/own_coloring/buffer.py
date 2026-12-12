
def from_stp_to_nns(stamp:object)->int:
    """  
    
        Function aimed to convert header time
        to nanoseconds

        Params:
            stamp(object): 
                The header timestamp

        Returns:
            nns(int):
                The nanoseconds value
    
    """
    return int(stamp.sec)*1_000_000_000 + int(stamp.nanosec)


class Buffer():

    def __init__(self, maxlen:int, delta:int = 4_000_000_000):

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

        # Add new entrance in dict
        self.images[ts] = data

        # Remove due to overload
        while len(self.images)>self.maxlen:
            oldest = min(self.images)
            del self.images[oldest]
    
    
    def get(self, ts:int)->None:
        return self.images.get(ts)