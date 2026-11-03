// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from data_msgs:msg/TestData.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "data_msgs/msg/test_data.hpp"


#ifndef DATA_MSGS__MSG__DETAIL__TEST_DATA__TRAITS_HPP_
#define DATA_MSGS__MSG__DETAIL__TEST_DATA__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "data_msgs/msg/detail/test_data__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

namespace data_msgs
{

namespace msg
{

inline void to_flow_style_yaml(
  const TestData & msg,
  std::ostream & out)
{
  out << "{";
  // member: test_num
  {
    out << "test_num: ";
    rosidl_generator_traits::value_to_yaml(msg.test_num, out);
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const TestData & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: test_num
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "test_num: ";
    rosidl_generator_traits::value_to_yaml(msg.test_num, out);
    out << "\n";
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const TestData & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace msg

}  // namespace data_msgs

namespace rosidl_generator_traits
{

[[deprecated("use data_msgs::msg::to_block_style_yaml() instead")]]
inline void to_yaml(
  const data_msgs::msg::TestData & msg,
  std::ostream & out, size_t indentation = 0)
{
  data_msgs::msg::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use data_msgs::msg::to_yaml() instead")]]
inline std::string to_yaml(const data_msgs::msg::TestData & msg)
{
  return data_msgs::msg::to_yaml(msg);
}

template<>
inline const char * data_type<data_msgs::msg::TestData>()
{
  return "data_msgs::msg::TestData";
}

template<>
inline const char * name<data_msgs::msg::TestData>()
{
  return "data_msgs/msg/TestData";
}

template<>
struct has_fixed_size<data_msgs::msg::TestData>
  : std::integral_constant<bool, true> {};

template<>
struct has_bounded_size<data_msgs::msg::TestData>
  : std::integral_constant<bool, true> {};

template<>
struct is_message<data_msgs::msg::TestData>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // DATA_MSGS__MSG__DETAIL__TEST_DATA__TRAITS_HPP_
