// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from data_msgs:msg/TestData.idl
// generated code does not contain a copyright notice

#include "data_msgs/msg/detail/test_data__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_data_msgs
const rosidl_type_hash_t *
data_msgs__msg__TestData__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x1e, 0xb3, 0x05, 0xc4, 0xb5, 0x2c, 0x93, 0x27,
      0xf6, 0x64, 0x3f, 0xf1, 0x48, 0xab, 0x52, 0x10,
      0x5e, 0xc8, 0xe3, 0x70, 0xfc, 0xff, 0xdf, 0x74,
      0xb0, 0xb7, 0x1c, 0xea, 0xbc, 0x6a, 0x70, 0x32,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char data_msgs__msg__TestData__TYPE_NAME[] = "data_msgs/msg/TestData";

// Define type names, field names, and default values
static char data_msgs__msg__TestData__FIELD_NAME__test_num[] = "test_num";

static rosidl_runtime_c__type_description__Field data_msgs__msg__TestData__FIELDS[] = {
  {
    {data_msgs__msg__TestData__FIELD_NAME__test_num, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT64,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
data_msgs__msg__TestData__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {data_msgs__msg__TestData__TYPE_NAME, 22, 22},
      {data_msgs__msg__TestData__FIELDS, 1, 1},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "int64 test_num";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
data_msgs__msg__TestData__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {data_msgs__msg__TestData__TYPE_NAME, 22, 22},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 15, 15},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
data_msgs__msg__TestData__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *data_msgs__msg__TestData__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}
