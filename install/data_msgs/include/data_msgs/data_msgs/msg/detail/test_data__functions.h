// generated from rosidl_generator_c/resource/idl__functions.h.em
// with input from data_msgs:msg/TestData.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "data_msgs/msg/test_data.h"


#ifndef DATA_MSGS__MSG__DETAIL__TEST_DATA__FUNCTIONS_H_
#define DATA_MSGS__MSG__DETAIL__TEST_DATA__FUNCTIONS_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stdlib.h>

#include "rosidl_runtime_c/action_type_support_struct.h"
#include "rosidl_runtime_c/message_type_support_struct.h"
#include "rosidl_runtime_c/service_type_support_struct.h"
#include "rosidl_runtime_c/type_description/type_description__struct.h"
#include "rosidl_runtime_c/type_description/type_source__struct.h"
#include "rosidl_runtime_c/type_hash.h"
#include "rosidl_runtime_c/visibility_control.h"
#include "data_msgs/msg/rosidl_generator_c__visibility_control.h"

#include "data_msgs/msg/detail/test_data__struct.h"

/// Initialize msg/TestData message.
/**
 * If the init function is called twice for the same message without
 * calling fini inbetween previously allocated memory will be leaked.
 * \param[in,out] msg The previously allocated message pointer.
 * Fields without a default value will not be initialized by this function.
 * You might want to call memset(msg, 0, sizeof(
 * data_msgs__msg__TestData
 * )) before or use
 * data_msgs__msg__TestData__create()
 * to allocate and initialize the message.
 * \return true if initialization was successful, otherwise false
 */
ROSIDL_GENERATOR_C_PUBLIC_data_msgs
bool
data_msgs__msg__TestData__init(data_msgs__msg__TestData * msg);

/// Finalize msg/TestData message.
/**
 * \param[in,out] msg The allocated message pointer.
 */
ROSIDL_GENERATOR_C_PUBLIC_data_msgs
void
data_msgs__msg__TestData__fini(data_msgs__msg__TestData * msg);

/// Create msg/TestData message.
/**
 * It allocates the memory for the message, sets the memory to zero, and
 * calls
 * data_msgs__msg__TestData__init().
 * \return The pointer to the initialized message if successful,
 * otherwise NULL
 */
ROSIDL_GENERATOR_C_PUBLIC_data_msgs
data_msgs__msg__TestData *
data_msgs__msg__TestData__create(void);

/// Destroy msg/TestData message.
/**
 * It calls
 * data_msgs__msg__TestData__fini()
 * and frees the memory of the message.
 * \param[in,out] msg The allocated message pointer.
 */
ROSIDL_GENERATOR_C_PUBLIC_data_msgs
void
data_msgs__msg__TestData__destroy(data_msgs__msg__TestData * msg);

/// Check for msg/TestData message equality.
/**
 * \param[in] lhs The message on the left hand size of the equality operator.
 * \param[in] rhs The message on the right hand size of the equality operator.
 * \return true if messages are equal, otherwise false.
 */
ROSIDL_GENERATOR_C_PUBLIC_data_msgs
bool
data_msgs__msg__TestData__are_equal(const data_msgs__msg__TestData * lhs, const data_msgs__msg__TestData * rhs);

/// Copy a msg/TestData message.
/**
 * This functions performs a deep copy, as opposed to the shallow copy that
 * plain assignment yields.
 *
 * \param[in] input The source message pointer.
 * \param[out] output The target message pointer, which must
 *   have been initialized before calling this function.
 * \return true if successful, or false if either pointer is null
 *   or memory allocation fails.
 */
ROSIDL_GENERATOR_C_PUBLIC_data_msgs
bool
data_msgs__msg__TestData__copy(
  const data_msgs__msg__TestData * input,
  data_msgs__msg__TestData * output);

/// Retrieve pointer to the hash of the description of this type.
ROSIDL_GENERATOR_C_PUBLIC_data_msgs
const rosidl_type_hash_t *
data_msgs__msg__TestData__get_type_hash(
  const rosidl_message_type_support_t * type_support);

/// Retrieve pointer to the description of this type.
ROSIDL_GENERATOR_C_PUBLIC_data_msgs
const rosidl_runtime_c__type_description__TypeDescription *
data_msgs__msg__TestData__get_type_description(
  const rosidl_message_type_support_t * type_support);

/// Retrieve pointer to the single raw source text that defined this type.
ROSIDL_GENERATOR_C_PUBLIC_data_msgs
const rosidl_runtime_c__type_description__TypeSource *
data_msgs__msg__TestData__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support);

/// Retrieve pointer to the recursive raw sources that defined the description of this type.
ROSIDL_GENERATOR_C_PUBLIC_data_msgs
const rosidl_runtime_c__type_description__TypeSource__Sequence *
data_msgs__msg__TestData__get_type_description_sources(
  const rosidl_message_type_support_t * type_support);

/// Initialize array of msg/TestData messages.
/**
 * It allocates the memory for the number of elements and calls
 * data_msgs__msg__TestData__init()
 * for each element of the array.
 * \param[in,out] array The allocated array pointer.
 * \param[in] size The size / capacity of the array.
 * \return true if initialization was successful, otherwise false
 * If the array pointer is valid and the size is zero it is guaranteed
 # to return true.
 */
ROSIDL_GENERATOR_C_PUBLIC_data_msgs
bool
data_msgs__msg__TestData__Sequence__init(data_msgs__msg__TestData__Sequence * array, size_t size);

/// Finalize array of msg/TestData messages.
/**
 * It calls
 * data_msgs__msg__TestData__fini()
 * for each element of the array and frees the memory for the number of
 * elements.
 * \param[in,out] array The initialized array pointer.
 */
ROSIDL_GENERATOR_C_PUBLIC_data_msgs
void
data_msgs__msg__TestData__Sequence__fini(data_msgs__msg__TestData__Sequence * array);

/// Create array of msg/TestData messages.
/**
 * It allocates the memory for the array and calls
 * data_msgs__msg__TestData__Sequence__init().
 * \param[in] size The size / capacity of the array.
 * \return The pointer to the initialized array if successful, otherwise NULL
 */
ROSIDL_GENERATOR_C_PUBLIC_data_msgs
data_msgs__msg__TestData__Sequence *
data_msgs__msg__TestData__Sequence__create(size_t size);

/// Destroy array of msg/TestData messages.
/**
 * It calls
 * data_msgs__msg__TestData__Sequence__fini()
 * on the array,
 * and frees the memory of the array.
 * \param[in,out] array The initialized array pointer.
 */
ROSIDL_GENERATOR_C_PUBLIC_data_msgs
void
data_msgs__msg__TestData__Sequence__destroy(data_msgs__msg__TestData__Sequence * array);

/// Check for msg/TestData message array equality.
/**
 * \param[in] lhs The message array on the left hand size of the equality operator.
 * \param[in] rhs The message array on the right hand size of the equality operator.
 * \return true if message arrays are equal in size and content, otherwise false.
 */
ROSIDL_GENERATOR_C_PUBLIC_data_msgs
bool
data_msgs__msg__TestData__Sequence__are_equal(const data_msgs__msg__TestData__Sequence * lhs, const data_msgs__msg__TestData__Sequence * rhs);

/// Copy an array of msg/TestData messages.
/**
 * This functions performs a deep copy, as opposed to the shallow copy that
 * plain assignment yields.
 *
 * \param[in] input The source array pointer.
 * \param[out] output The target array pointer, which must
 *   have been initialized before calling this function.
 * \return true if successful, or false if either pointer
 *   is null or memory allocation fails.
 */
ROSIDL_GENERATOR_C_PUBLIC_data_msgs
bool
data_msgs__msg__TestData__Sequence__copy(
  const data_msgs__msg__TestData__Sequence * input,
  data_msgs__msg__TestData__Sequence * output);

#ifdef __cplusplus
}
#endif

#endif  // DATA_MSGS__MSG__DETAIL__TEST_DATA__FUNCTIONS_H_
