cmake_minimum_required(VERSION 3.25)

if(NOT DEFINED MYGAMEENGINE_IS_MASTER_PROJECT)
  set(MYGAMEENGINE_IS_MASTER_PROJECT ON)
  if(DEFINED PROJECT_NAME)
    set(MYGAMEENGINE_IS_MASTER_PROJECT OFF)
  endif()
endif()

if(MYGAMEENGINE_IS_MASTER_PROJECT)
  message(FATAL_ERROR "There's no point in compiling MyGameEngine as standalone project for now")
endif()

project(MyGameEngine
  VERSION 0.1.0.0
  LANGUAGES CXX)

#
# Check the compiler & linker. Currently we require MSVC frontends for both compiler and linker. While MSVC might work
# we recommend to use Clang.
#

if(NOT CMAKE_CXX_COMPILER_ID STREQUAL "MSVC" AND NOT CMAKE_CXX_COMPILER_FRONTEND_VARIANT STREQUAL "MSVC")
  message(FATAL_ERROR "You must use a compiler with MSVC frontend. Current compiler is: ${CMAKE_CXX_COMPILER_ID} "
    "(with frontend: ${CMAKE_CXX_COMPILER_FRONTEND_VARIANT})")
endif()

if(NOT CMAKE_CXX_COMPILER_ID STREQUAL "Clang")
  message(WARNING "Recommended compiler is Clang. MyGameEngine may not work properly (your compiler is ${CMAKE_CXX_COMPILER_ID})")
endif()

if(NOT CMAKE_CXX_COMPILER_LINKER_ID STREQUAL "MSVC" AND NOT CMAKE_CXX_COMPILER_LINKER_FRONTEND_VARIANT STREQUAL "MSVC")
  message(FATAL_ERROR "You must use a linker with MSVC frontend. Current linker is: ${CMAKE_CXX_COMPILER_LINKER_ID} "
    "(with frontend: ${CMAKE_CXX_COMPILER_LINKER_FRONTEND_VARIANT})")
endif()

#
# Variables
#

set(MYGAMEENGINE_ROOT_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}/..")

#
# Add third-party dependencies.
#

# fmtlib
# Used for string formatting (e.g. for logging).
set(FMT_MASTER_PROJECT OFF)
add_subdirectory("${MYGAMEENGINE_ROOT_DIRECTORY}/ThirdParty/fmtlib" "${CMAKE_CURRENT_BINARY_DIR}/ThirdParty/fmtlib")

#
# Include some generic CMake utilities
#

include("Utilities.cmake")

#
# Include engine sources
#

add_subdirectory("${MYGAMEENGINE_ROOT_DIRECTORY}/Source/Core" "${CMAKE_CURRENT_BINARY_DIR}/Source/Core")
add_subdirectory("${MYGAMEENGINE_ROOT_DIRECTORY}/Source/Engine" "${CMAKE_CURRENT_BINARY_DIR}/Source/Engine")
add_subdirectory("${MYGAMEENGINE_ROOT_DIRECTORY}/Source/Graphics/OpenGL" "${CMAKE_CURRENT_BINARY_DIR}/Source/Graphics/OpenGL")

add_library(MyGameEngine INTERFACE)
target_link_libraries(MyGameEngine INTERFACE
  MyGameEngine.Core
  MyGameEngine.Engine
  MyGameEngine.Graphics.OpenGL
)
