#[cfg(feature = "serde")]
use serde::{Deserialize, Serialize};


#[link(name = "data_msgs__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__data_msgs__msg__TestData() -> *const std::ffi::c_void;
}

#[link(name = "data_msgs__rosidl_generator_c")]
extern "C" {
    fn data_msgs__msg__TestData__init(msg: *mut TestData) -> bool;
    fn data_msgs__msg__TestData__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<TestData>, size: usize) -> bool;
    fn data_msgs__msg__TestData__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<TestData>);
    fn data_msgs__msg__TestData__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<TestData>, out_seq: *mut rosidl_runtime_rs::Sequence<TestData>) -> bool;
}

// Corresponds to data_msgs__msg__TestData
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct TestData {

    // This member is not documented.
    #[allow(missing_docs)]
    pub test_num: i64,

}



impl Default for TestData {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !data_msgs__msg__TestData__init(&mut msg as *mut _) {
        panic!("Call to data_msgs__msg__TestData__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for TestData {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { data_msgs__msg__TestData__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { data_msgs__msg__TestData__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { data_msgs__msg__TestData__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for TestData {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for TestData where Self: Sized {
  const TYPE_NAME: &'static str = "data_msgs/msg/TestData";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__data_msgs__msg__TestData() }
  }
}


