#pragma once

// Epic の Developer Portal の「Product Settings」にある、このゲームの番号。
// SDK（C SDK の Include・Lib・Bin）は、git に入れない ThirdParty/EOS に置く。
// Client Secret は、git に入れない EosSecret.h に置く：inline constexpr const char* kEosClientSecret = "...";
// Client Secret は、配るゲームの中から取り出せる。守りは、Developer Portal の Client Policy の許可を、使う機能だけに絞ること。
// TrustedServer のポリシーの Client は、ゲームに入れない。
inline constexpr const char* kEosProductName  = "TestGame";
inline constexpr const char* kEosProductId    = "8986e278fa7c453b89940a5db8d2bb1a";
inline constexpr const char* kEosSandboxId    = "a15e2b14647d4b54a40ed58c4129730e";
inline constexpr const char* kEosDeploymentId = "a9bb8a39dd3e4591a47a7d47530898d8";
inline constexpr const char* kEosClientId     = "xyza7891NbfFQzCTOwe0ZeUGGTL8i2qV";
