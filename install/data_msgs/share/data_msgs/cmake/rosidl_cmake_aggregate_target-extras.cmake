# generated from rosidl_cmake/cmake/rosidl_cmake_aggregate_target-extras.cmake.in

# Create a convenience aggregate target data_msgs::data_msgs
# that links all generated interface targets, so downstream packages can use
# a single modern CMake target name instead of ${data_msgs_TARGETS}.
if(data_msgs_TARGETS AND NOT TARGET data_msgs::data_msgs)
  add_library(data_msgs::data_msgs INTERFACE IMPORTED)
  set_target_properties(data_msgs::data_msgs PROPERTIES
    INTERFACE_LINK_LIBRARIES "${data_msgs_TARGETS}")
endif()
