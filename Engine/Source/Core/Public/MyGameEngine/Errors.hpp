#pragma once

#include "MyGameEngine/String.hpp"
#include <fmt/format.h> // FIXME should we really include it in here?
#include <memory>
#include <string_view>
#include <source_location>
#include <stacktrace>

struct Error {
  String information;
  std::source_location sourceLocation;
  std::source_location originalSourceLocation;
};

/**
 * Represents a function result that can either be a @a T value or an error. @a T can be void. In this case, successful
 * result of a function does not carry any value.
 */
template <typename T = void>
class Failable;

template <typename T>
  requires (!std::is_void_v<T> && !std::is_same_v<T, Error>)
class Failable<T> final {
public:
  template <std::convertible_to<T> T2>
  inline explicit(false) Failable(T2&& result) : m_successful(true) {
    new (GetStoredT()) T (std::move(result));
  }

  inline explicit(false) Failable(Error&& error) : m_successful(false) {
    new (GetStoredError()) Error (std::move(error));
  }

  Failable(Failable const&) = delete;
  Failable(Failable&&) = delete;
  Failable& operator=(Failable const&) = delete;
  Failable& operator=(Failable&&) = delete;

  inline ~Failable() {
    if (m_successful)
      GetStoredT()->~T();
    else
      GetStoredError()->~Error();
  }

public:
  inline bool IsSuccess() const noexcept {
    return m_successful;
  }

  inline bool IsFailure() const noexcept {
    return !m_successful;
  }

  inline T&& TakeResult() noexcept {
    return std::move(*GetStoredT());
  }

  inline Error const& GetError() const noexcept {
    return *GetStoredError();
  }

private:
  static constexpr size_t StorageSize = std::max(sizeof(T), sizeof(Error));
  static constexpr size_t StorageAlignment = std::max(alignof(T), alignof(Error));

  inline T* GetStoredT() noexcept {
    return reinterpret_cast<T*>(&m_storage[0]);
  }

  inline T const* GetStoredT() const noexcept {
    return reinterpret_cast<T const*>(&m_storage[0]);
  }

  inline Error* GetStoredError() noexcept {
    return reinterpret_cast<Error*>(&m_storage[0]);
  }

  inline Error const* GetStoredError() const noexcept {
    return reinterpret_cast<Error const*>(&m_storage[0]);
  }

  bool m_successful;
  alignas(StorageAlignment) char m_storage[StorageSize] {};
};

namespace ErrorUtils {

String GetWin32ErrorCodeString(unsigned long errorCode);

namespace Detail {

inline String MakeWin32FunctionFailureErrorInfoString(std::string_view fmtStr, unsigned long errorCode) {
  fmt::memory_buffer buf {};
  fmt::detail::vformat_to(buf, fmtStr, fmt::vargs<unsigned long>{{errorCode}});

  auto infoString = String::DirectFromASCII(std::string_view { buf.data(), buf.size() });
  infoString += GetWin32ErrorCodeString(errorCode);

  return infoString;
}

} // namespace Detail

} // namespace ErrorUtils

#define MAKE_WIN32_FUNCTION_FAILURE_ERROR(WIN32_FUNC_NAME, INFORMATION)                                                \
  ::Error {                                                                                                            \
    .information = ::ErrorUtils::Detail::MakeWin32FunctionFailureErrorInfoString(                                      \
      INFORMATION ": " WIN32_FUNC_NAME "() failed with 0x{:08X}: ", ::GetLastError()),                                 \
    .sourceLocation = std::source_location::current(), .originalSourceLocation = std::source_location::current()       \
  }