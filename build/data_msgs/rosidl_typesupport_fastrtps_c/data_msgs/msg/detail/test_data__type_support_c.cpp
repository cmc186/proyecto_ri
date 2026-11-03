// generated from rosidl_typesupport_fastrtps_c/resource/idl__type_support_c.cpp.em
// with input from data_msgs:msg/TestData.idl
// generated code does not contain a copyright notice
#include "data_msgs/msg/detail/test_data__rosidl_typesupport_fastrtps_c.h"


#include <cassert>
#include <cstddef>
#include <limits>
#include <string>
#include "rosidl_typesupport_fastrtps_c/identifier.h"
#include "rosidl_typesupport_fastrtps_c/serialization_helpers.hpp"
#include "rosidl_typesupport_fastrtps_c/wstring_conversion.hpp"
#include "rosidl_typesupport_fastrtps_cpp/message_type_support.h"
#include "data_msgs/msg/rosidl_typesupport_fastrtps_c__visibility_control.h"
#include "data_msgs/msg/detail/test_data__struct.h"
#include "data_msgs/msg/detail/test_data__functions.h"
#include "fastcdr/Cdr.h"

#ifndef _WIN32
# pragma GCC diagnostic push
# pragma GCC diagnostic ignored "-Wunused-parameter"
# ifdef __clang__
#  pragma clang diagnostic ignored "-Wdeprecated-register"
#  pragma clang diagnostic ignored "-Wreturn-type-c-linkage"
# endif
#endif
#ifndef _WIN32
# pragma GCC diagnostic pop
#endif

// includes and forward declarations of message dependencies and their conversion functions

#if defined(__cplusplus)
extern "C"
{
#endif


// forward declare type support functions


using _TestData__ros_msg_type = data_msgs__msg__TestData;


ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_data_msgs
bool cdr_serialize_data_msgs__msg__TestData(
  const data_msgs__msg__TestData * ros_message,
  eprosima::fastcdr::Cdr & cdr)
{
  // Field name: test_num
  {
    cdr << ros_message->test_num;
  }

  return true;
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_data_msgs
bool cdr_deserialize_data_msgs__msg__TestData(
  eprosima::fastcdr::Cdr & cdr,
  data_msgs__msg__TestData * ros_message)
{
  // Field name: test_num
  {
    cdr >> ros_message->test_num;
  }

  return true;
}  // NOLINT(readability/fn_size)


ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_data_msgs
size_t get_serialized_size_data_msgs__msg__TestData(
  const void * untyped_ros_message,
  size_t current_alignment)
{
  const _TestData__ros_msg_type * ros_message = static_cast<const _TestData__ros_msg_type *>(untyped_ros_message);
  (void)ros_message;
  size_t initial_alignment = current_alignment;

  const size_t padding = 4;
  const size_t wchar_size = 4;
  (void)padding;
  (void)wchar_size;

  // Field name: test_num
  {
    size_t item_size = sizeof(ros_message->test_num);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  return current_alignment - initial_alignment;
}


ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_data_msgs
size_t max_serialized_size_data_msgs__msg__TestData(
  bool & full_bounded,
  bool & is_plain,
  size_t current_alignment)
{
  size_t initial_alignment = current_alignment;

  const size_t padding = 4;
  const size_t wchar_size = 4;
  size_t last_member_size = 0;
  (void)last_member_size;
  (void)padding;
  (void)wchar_size;

  full_bounded = true;
  is_plain = true;

  // Field name: test_num
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint64_t);
    current_alignment += array_size * sizeof(uint64_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint64_t));
  }


  size_t ret_val = current_alignment - initial_alignment;
  if (is_plain) {
    // All members are plain, and type is not empty.
    // We still need to check that the in-memory alignment
    // is the same as the CDR mandated alignment.
    using DataType = data_msgs__msg__TestData;
    is_plain =
      (
      offsetof(DataType, test_num) +
      last_member_size
      ) == ret_val;
  }
  return ret_val;
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_data_msgs
bool cdr_serialize_key_data_msgs__msg__TestData(
  const data_msgs__msg__TestData * ros_message,
  eprosima::fastcdr::Cdr & cdr)
{
  // Field name: test_num
  {
    cdr << ros_message->test_num;
  }

  return true;
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_data_msgs
size_t get_serialized_size_key_data_msgs__msg__TestData(
  const void * untyped_ros_message,
  size_t current_alignment)
{
  const _TestData__ros_msg_type * ros_message = static_cast<const _TestData__ros_msg_type *>(untyped_ros_message);
  (void)ros_message;

  size_t initial_alignment = current_alignment;

  const size_t padding = 4;
  const size_t wchar_size = 4;
  (void)padding;
  (void)wchar_size;

  // Field name: test_num
  {
    size_t item_size = sizeof(ros_message->test_num);
    current_alignment += item_size +
      eprosima::fastcdr::Cdr::alignment(current_alignment, item_size);
  }

  return current_alignment - initial_alignment;
}

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_data_msgs
size_t max_serialized_size_key_data_msgs__msg__TestData(
  bool & full_bounded,
  bool & is_plain,
  size_t current_alignment)
{
  size_t initial_alignment = current_alignment;

  const size_t padding = 4;
  const size_t wchar_size = 4;
  size_t last_member_size = 0;
  (void)last_member_size;
  (void)padding;
  (void)wchar_size;

  full_bounded = true;
  is_plain = true;
  // Field name: test_num
  {
    size_t array_size = 1;
    last_member_size = array_size * sizeof(uint64_t);
    current_alignment += array_size * sizeof(uint64_t) +
      eprosima::fastcdr::Cdr::alignment(current_alignment, sizeof(uint64_t));
  }

  size_t ret_val = current_alignment - initial_alignment;
  if (is_plain) {
    // All members are plain, and type is not empty.
    // We still need to check that the in-memory alignment
    // is the same as the CDR mandated alignment.
    using DataType = data_msgs__msg__TestData;
    is_plain =
      (
      offsetof(DataType, test_num) +
      last_member_size
      ) == ret_val;
  }
  return ret_val;
}


static bool _TestData__cdr_serialize(
  const void * untyped_ros_message,
  eprosima::fastcdr::Cdr & cdr)
{
  if (!untyped_ros_message) {
    fprintf(stderr, "ros message handle is null\n");
    return false;
  }
  const data_msgs__msg__TestData * ros_message = static_cast<const data_msgs__msg__TestData *>(untyped_ros_message);
  (void)ros_message;
  return cdr_serialize_data_msgs__msg__TestData(ros_message, cdr);
}

static bool _TestData__cdr_deserialize(
  eprosima::fastcdr::Cdr & cdr,
  void * untyped_ros_message)
{
  if (!untyped_ros_message) {
    fprintf(stderr, "ros message handle is null\n");
    return false;
  }
  data_msgs__msg__TestData * ros_message = static_cast<data_msgs__msg__TestData *>(untyped_ros_message);
  (void)ros_message;
  return cdr_deserialize_data_msgs__msg__TestData(cdr, ros_message);
}

static uint32_t _TestData__get_serialized_size(const void * untyped_ros_message)
{
  return static_cast<uint32_t>(
    get_serialized_size_data_msgs__msg__TestData(
      untyped_ros_message, 0));
}

static size_t _TestData__max_serialized_size(char & bounds_info)
{
  bool full_bounded;
  bool is_plain;
  size_t ret_val;

  ret_val = max_serialized_size_data_msgs__msg__TestData(
    full_bounded, is_plain, 0);

  bounds_info =
    is_plain ? ROSIDL_TYPESUPPORT_FASTRTPS_PLAIN_TYPE :
    full_bounded ? ROSIDL_TYPESUPPORT_FASTRTPS_BOUNDED_TYPE : ROSIDL_TYPESUPPORT_FASTRTPS_UNBOUNDED_TYPE;
  return ret_val;
}


static message_type_support_callbacks_t __callbacks_TestData = {
  "data_msgs::msg",
  "TestData",
  _TestData__cdr_serialize,
  _TestData__cdr_deserialize,
  _TestData__get_serialized_size,
  _TestData__max_serialized_size,
  nullptr
};

static rosidl_message_type_support_t _TestData__type_support = {
  rosidl_typesupport_fastrtps_c__identifier,
  &__callbacks_TestData,
  get_message_typesupport_handle_function,
  &data_msgs__msg__TestData__get_type_hash,
  &data_msgs__msg__TestData__get_type_description,
  &data_msgs__msg__TestData__get_type_description_sources,
};

const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_fastrtps_c, data_msgs, msg, TestData)() {
  return &_TestData__type_support;
}

#if defined(__cplusplus)
}
#endif
