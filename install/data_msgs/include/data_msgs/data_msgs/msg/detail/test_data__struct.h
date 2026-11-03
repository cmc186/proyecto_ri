// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from data_msgs:msg/TestData.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "data_msgs/msg/test_data.h"


#ifndef DATA_MSGS__MSG__DETAIL__TEST_DATA__STRUCT_H_
#define DATA_MSGS__MSG__DETAIL__TEST_DATA__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

// Constants defined in the message

/// Struct defined in msg/TestData in the package data_msgs.
typedef struct data_msgs__msg__TestData
{
  int64_t test_num;
} data_msgs__msg__TestData;

// Struct for a sequence of data_msgs__msg__TestData.
typedef struct data_msgs__msg__TestData__Sequence
{
  data_msgs__msg__TestData * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} data_msgs__msg__TestData__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // DATA_MSGS__MSG__DETAIL__TEST_DATA__STRUCT_H_
