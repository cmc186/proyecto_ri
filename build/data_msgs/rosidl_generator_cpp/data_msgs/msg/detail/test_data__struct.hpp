// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from data_msgs:msg/TestData.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "data_msgs/msg/test_data.hpp"


#ifndef DATA_MSGS__MSG__DETAIL__TEST_DATA__STRUCT_HPP_
#define DATA_MSGS__MSG__DETAIL__TEST_DATA__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


#ifndef _WIN32
# define DEPRECATED__data_msgs__msg__TestData __attribute__((deprecated))
#else
# define DEPRECATED__data_msgs__msg__TestData __declspec(deprecated)
#endif

namespace data_msgs
{

namespace msg
{

// message struct
template<class ContainerAllocator>
struct TestData_
{
  using Type = TestData_<ContainerAllocator>;

  explicit TestData_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->test_num = 0ll;
    }
  }

  explicit TestData_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    (void)_alloc;
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->test_num = 0ll;
    }
  }

  // field types and members
  using _test_num_type =
    int64_t;
  _test_num_type test_num;

  // setters for named parameter idiom
  Type & set__test_num(
    const int64_t & _arg)
  {
    this->test_num = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    data_msgs::msg::TestData_<ContainerAllocator> *;
  using ConstRawPtr =
    const data_msgs::msg::TestData_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<data_msgs::msg::TestData_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<data_msgs::msg::TestData_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      data_msgs::msg::TestData_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<data_msgs::msg::TestData_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      data_msgs::msg::TestData_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<data_msgs::msg::TestData_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<data_msgs::msg::TestData_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<data_msgs::msg::TestData_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__data_msgs__msg__TestData
    std::shared_ptr<data_msgs::msg::TestData_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__data_msgs__msg__TestData
    std::shared_ptr<data_msgs::msg::TestData_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const TestData_ & other) const
  {
    if (this->test_num != other.test_num) {
      return false;
    }
    return true;
  }
  bool operator!=(const TestData_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct TestData_

// alias to use template instance with default allocator
using TestData =
  data_msgs::msg::TestData_<std::allocator<void>>;

// constant definitions

}  // namespace msg

}  // namespace data_msgs

#endif  // DATA_MSGS__MSG__DETAIL__TEST_DATA__STRUCT_HPP_
