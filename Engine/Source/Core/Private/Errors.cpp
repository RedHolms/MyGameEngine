#include <MyGameEngine/Errors.hpp>

#include <MyGameEngine/Bytes.hpp>
#include <MyGameEngine/Win32Inc.hpp>

String ErrorUtils::GetWin32ErrorCodeString(unsigned long errorCode) {
  LPWSTR messageBuffer = nullptr;
  FormatMessageW(
    FORMAT_MESSAGE_ALLOCATE_BUFFER | FORMAT_MESSAGE_FROM_SYSTEM | FORMAT_MESSAGE_IGNORE_INSERTS,
    nullptr,
    errorCode,
    MAKELANGID(LANG_NEUTRAL, SUBLANG_DEFAULT),
    (LPWSTR)&messageBuffer,
    0,
    nullptr
  );

  if (messageBuffer == nullptr)
    return U"Cannot format error message string"_s;

  size_t messageLength = std::char_traits<wchar_t>::length(messageBuffer);

  // Remove spaces at the end of the string
  while (isspace(messageBuffer[messageLength - 1]))
    --messageLength;

  auto result = String::Decode(Bytes(messageBuffer, messageLength * sizeof(wchar_t)), Encoding::WCHAR);
  LocalFree(messageBuffer);

  return result;
}
