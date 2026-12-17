add_library(MyGameEngine_Core STATIC)
add_library(MyGameEngine::Core ALIAS MyGameEngine_Core)

target_sources(MyGameEngine_Core PRIVATE
  "Private/Serialization/Formats/PNG/PNGDecoder.cpp"
  "Private/Serialization/Formats/PNG/PNGParser.cpp"
  "Private/String/Encodings/ASCII.cpp"
  "Private/String/Encodings/ASCII.hpp"
  "Private/String/Encodings/Base.hpp"
  "Private/String/Encodings/Encodings.cpp"
  "Private/String/Encodings/UTF8.cpp"
  "Private/String/Encodings/UTF8.hpp"
  "Private/String/Encodings/UTF16.cpp"
  "Private/String/Encodings/UTF16.hpp"
  "Private/String/Encodings/UTF32.cpp"
  "Private/String/Encodings/UTF32.hpp"
  "Private/String/Encodings/WCHAR.hpp"
  "Private/Win32/FileSystem/File.cpp"
  "Private/Win32/FileSystem/Path.cpp"
  "Private/Assert.cpp"
  "Private/Console.cpp"
  "Private/DataSource.cpp"
  "Private/Errors.cpp"
  "Private/Logging.cpp"
  "Private/ThreadInfo.cpp"
)

target_sources(MyGameEngine_Core PUBLIC
  "Public/MyGameEngine/FileSystem/File.hpp"
  "Public/MyGameEngine/FileSystem/Path.hpp"
  "Public/MyGameEngine/Logging/VerbosityColors.hpp"
  "Public/MyGameEngine/Platform/PlatformInfo.hpp"
  "Public/MyGameEngine/Serialization/Formats/PNG/PNGDecoder.hpp"
  "Public/MyGameEngine/Serialization/Formats/PNG/PNGParser.hpp"
  "Public/MyGameEngine/Serialization/ByteStream.hpp"
  "Public/MyGameEngine/Assert.hpp"
  "Public/MyGameEngine/Bytes.hpp"
  "Public/MyGameEngine/Console.hpp"
  "Public/MyGameEngine/DataSource.hpp"
  "Public/MyGameEngine/EncodedString.hpp"
  "Public/MyGameEngine/Errors.hpp"
  "Public/MyGameEngine/Guards.hpp"
  "Public/MyGameEngine/IntTypes.hpp"
  "Public/MyGameEngine/Logging.hpp"
  "Public/MyGameEngine/MemoryUtils.hpp"
  "Public/MyGameEngine/PImpl.hpp"
  "Public/MyGameEngine/String.hpp"
  "Public/MyGameEngine/ThreadInfo.hpp"
  "Public/MyGameEngine/Win32Inc.hpp"
)

target_include_directories(MyGameEngine_Core
  PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}"
  PUBLIC "${CMAKE_CURRENT_SOURCE_DIR}/Public"
)

target_compile_features(MyGameEngine_Core PUBLIC cxx_std_26)

target_link_libraries(MyGameEngine_Core PUBLIC fmt::fmt)
