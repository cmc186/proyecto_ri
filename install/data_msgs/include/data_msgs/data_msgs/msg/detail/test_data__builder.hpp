// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from data_msgs:msg/TestData.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "data_msgs/msg/test_data.hpp"


#ifndef DATA_MSGS__MSG__DETAIL__TEST_DATA__BUILDER_HPP_
#define DATA_MSGS__MSG__DETAIL__TEST_DATA__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "data_msgs/msg/detail/test_data__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace data_msgs
{

namespace msg
{

namespace builder
{

class Init_TestData_test_num
{
public:
  Init_TestData_test_num()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  ::data_msgs::msg::TestData test_num(::data_msgs::msg::TestData::_test_num_type arg)
  {
    msg_.test_num = std::move(arg);
    return std::move(msg_);
  }

private:
  ::data_msgs::msg::TestData msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::data_msgs::msg::TestData>()
{
  return data_msgs::msg::builder::Init_TestData_test_num();
}

}  // namespace data_msgs

#endif  // DATA_MSGS__MSG__DETAIL__TEST_DATA__BUILDER_HPP_
