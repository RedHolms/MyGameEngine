cmake_minimum_required(VERSION 3.25)

project(
  ${GAME_INTERNAL_NAME}
  VERSION ${GAME_VERSION}
  LANGUAGES CXX
)

# Force static runtimes
set(CMAKE_MSVC_RUNTIME_LIBRARY "MultiThreaded$<$<CONFIG:Debug>:Debug>")

# Add the engine as subproject
add_subdirectory("${MYGAMEENGINE_CMAKE_DIRECTORY}" "${CMAKE_CURRENT_BINARY_DIR}/Engine")

add_executable(${GAME_EXECUTABLE_TARGET} WIN32)
target_link_libraries(${GAME_EXECUTABLE_TARGET} PRIVATE MyGameEngine)

# Add source files to the game's executable
target_sources(${GAME_EXECUTABLE_TARGET} PRIVATE
  "Source/main.cpp"
  "Source/WinMain.cpp"
)

# Remove all unused symbols from result binary
target_link_options(${GAME_EXECUTABLE_TARGET} PRIVATE "/OPT:REF,ICF")
