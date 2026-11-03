#[cfg(feature = "serde")]
use serde::{Deserialize, Serialize};



// Corresponds to data_msgs__msg__TestData

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct TestData {

    // This member is not documented.
    #[allow(missing_docs)]
    pub test_num: i64,

}



impl Default for TestData {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::TestData::default())
  }
}

impl rosidl_runtime_rs::Message for TestData {
  type RmwMsg = super::msg::rmw::TestData;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        test_num: msg.test_num,
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      test_num: msg.test_num,
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      test_num: msg.test_num,
    }
  }
}


