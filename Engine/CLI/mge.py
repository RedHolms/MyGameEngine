import sys
from typing import Any
import typer
import os
import yaml
import configparser
import subprocess
import questionary
import re
import json
import ctypes
from ctypes import wintypes
from pathlib import Path

engine_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
project_root = os.path.abspath(os.curdir)

engine_cfg_path = os.path.join(engine_root, "engine.properties")
engine_cfg = configparser.ConfigParser()
engine_cfg.read(engine_cfg_path)

project_yaml_path = os.path.join(project_root, "mge-game.yaml")

if not os.path.exists(project_yaml_path):
  print("Error: no 'mge-game.yaml'")
  exit(1)

with open(project_yaml_path, "rt", encoding="utf-8") as file:
  project_yaml = yaml.safe_load(file)

def check_project_yaml():
  required_engine_version = project_yaml["engine-version"]

  if required_engine_version != engine_cfg["engine"]["version"]:
    print("Error: the game targets engine version different from the current one")
    print("  Required engine version: %s, current engine version: %s" % (required_engine_version, engine_cfg["engine"]["version"]))
    exit(1)

check_project_yaml()

build_dir = os.path.join(project_root, "build")

def touch_build_directory():
  if not os.path.isdir(build_dir):
    if os.path.exists(build_dir):
      print("Error: there's a file named 'build' in the project directory")
      exit(1)
    os.mkdir(build_dir)
    open("build/.gitignore", "w+", encoding="utf-8").write(
      "*\n" +
      "# This directory is used for building a game made with MyGameEngine and should not be commited to your VCS\n"
    )

def get_PATH_directories() -> list[str]:
  path_env = os.environ["PATH"]

  if os.name == "nt":
    return [os.path.normpath(os.path.abspath(p)) for p in path_env.split(';')]
  else:
    print("Error: TODO support for current OS %s" % os.name)
    exit(1)

def find_cmake_executable() -> str:
  bin_paths = get_PATH_directories()
  for dir_path in bin_paths:
    cmake_exe = os.path.join(dir_path, "cmake.exe")
    if os.path.exists(cmake_exe):
      return os.path.normpath(cmake_exe)

  print("Error: Failed to find cmake executable in the PATH")
  exit(1)

cmake_exe_path = find_cmake_executable()

def get_clang_compiler_version(exe_path: str) -> str:
  compiler_version_full = subprocess.getoutput("\"%s\" -v" % exe_path)
  if not compiler_version_full.startswith("clang version "):
    print("Error: Invalid clang compiler at %s" % exe_path)
    exit(1)

  version_num_regex = re.compile(r"^clang version (\d+(\.\d+)*)", re.M | re.U)
  match = version_num_regex.match(compiler_version_full)
  if match is None:
    print("Error: Invalid clang compiler at %s" % exe_path)
    exit(1)

  return match[1]

def get_custom_compiler_path() -> str:
  return questionary.text("Enter path to clang-cl.exe to use:").ask()

def select_compiler() -> str:
  bin_paths = get_PATH_directories()

  available_compilers: list[tuple[str, str]] = []
  for dir_path in bin_paths:
    compiler_path = os.path.join(dir_path, "clang-cl.exe")
    if os.path.exists(compiler_path):
      available_compilers.append((compiler_path, get_clang_compiler_version(compiler_path)))

  if len(available_compilers) == 0:
    print("No valid clang-cl compiler found. You must enter it manually")
    return get_custom_compiler_path()

  cli_options: list[questionary.Choice] = []
  for i,(path,version) in enumerate(available_compilers):
    cli_options.append(questionary.Choice(f"{version} - {path}", value=i))

  cli_options.append(questionary.Choice("Manually select clang-cl compiler", value="_custom"))

  selected = questionary.select("Select clang-cl compiler to use for the game compilation:", choices=cli_options).ask()

  if selected == "_custom":
    return get_custom_compiler_path()

  return available_compilers[int(selected)][0]

def get_ninja_version(exe_path: str) -> str:
  return subprocess.getoutput("\"%s\" --version" % exe_path)

def get_custom_ninja_path() -> str:
  return questionary.text("Enter path to ninja.exe to use:").ask()

def select_ninja() -> str:
  bin_paths = get_PATH_directories()

  available_compilers: list[tuple[str, str]] = []
  for dir_path in bin_paths:
    compiler_path = os.path.join(dir_path, "ninja.exe")
    if os.path.exists(compiler_path):
      available_compilers.append((compiler_path, get_ninja_version(compiler_path)))

  if len(available_compilers) == 0:
    print("No valid Ninja found. You must enter it manually")
    return get_custom_ninja_path()

  cli_options: list[questionary.Choice] = []
  for i,(path,version) in enumerate(available_compilers):
    cli_options.append(questionary.Choice(f"{version} - {path}", value=i))

  cli_options.append(questionary.Choice("Manually select Ninja executable", value="_custom"))

  selected = questionary.select("Select Ninja to use for cmake build:", choices=cli_options).ask()

  if selected == "_custom":
    return get_custom_ninja_path()

  return available_compilers[int(selected)][0]

def build_cmake():
  pass

def find_vcvarsall() -> Path:
  program_files_x86 = Path(os.environ["ProgramFiles(x86)"])

  vswhere = program_files_x86 / "Microsoft Visual Studio" / "Installer" / "vswhere.exe"
  if not vswhere.exists():
    print(f"Error: Failed to find Visual Studio Installer ({vswhere} doesn't exist)")
    exit(1)

  result = subprocess.run(
    [
      str(vswhere),
      "-latest",
      "-products", "*",
      "-requires", "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
      "-property", "installationPath"
    ],
    capture_output=True,
    text=True,
    check=True
  )

  installation = result.stdout.strip()

  if not installation:
    print(f"Error: No Visual Studio installed (or C++ tools not installed)")
    exit(1)

  vcvarsall = Path(installation) / "VC" / "Auxiliary" / "Build" / "vcvarsall.bat"
  assert vcvarsall.exists()

  return vcvarsall

def get_virgin_environment() -> dict[str, str]:
  kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
  advapi32 = ctypes.WinDLL("advapi32", use_last_error=True)
  userenv = ctypes.WinDLL("userenv", use_last_error=True)

  TOKEN_QUERY = 0x0008
  TOKEN_DUPLICATE = 0x0002

  kernel32.GetCurrentProcess.restype = wintypes.HANDLE

  advapi32.OpenProcessToken.argtypes = [
    wintypes.HANDLE,
    wintypes.DWORD,
    ctypes.POINTER(wintypes.HANDLE)
  ]
  advapi32.OpenProcessToken.restype = wintypes.BOOL

  userenv.CreateEnvironmentBlock.argtypes = [
    ctypes.POINTER(ctypes.c_void_p),
    wintypes.HANDLE,
    wintypes.BOOL
  ]
  userenv.CreateEnvironmentBlock.restype = wintypes.BOOL

  userenv.DestroyEnvironmentBlock.argtypes = [ctypes.c_void_p]
  userenv.DestroyEnvironmentBlock.restype = wintypes.BOOL

  token = wintypes.HANDLE()
  block = ctypes.c_void_p()

  if not advapi32.OpenProcessToken(
    kernel32.GetCurrentProcess(),
    TOKEN_QUERY | TOKEN_DUPLICATE,
    ctypes.byref(token)
  ):
    raise ctypes.WinError(ctypes.get_last_error())

  try:
    if not userenv.CreateEnvironmentBlock(
      ctypes.byref(block),
      token,
      False
    ):
      raise ctypes.WinError(ctypes.get_last_error())

    environment: dict[str, str] = {}
    offset = 0
    wchar_size = ctypes.sizeof(ctypes.c_wchar)

    while True:
      assert block.value is not None
      entry = ctypes.wstring_at(block.value + offset)

      if not entry:
        break

      offset += (len(entry) + 1) * wchar_size

      # Skip special entries
      if entry.startswith("="):
        continue

      name, separator, value = entry.partition("=")

      if separator:
        environment[name] = value

    return environment

  finally:
    if block:
      userenv.DestroyEnvironmentBlock(block)

    kernel32.CloseHandle(token)

def construct_windows_kits_environment(vcvarsall: Path, architecture: str = "x64") -> dict[str, str]:
  base_env = get_virgin_environment()

  result = subprocess.run(
    [
      os.environ.get("COMSPEC", "cmd.exe"), "/d", "/c",
      "call", vcvarsall, architecture, ">nul", "&&",
      "set"
    ],
    capture_output=True,
    check=True,
    encoding="mbcs",
    errors="replace",
    env=base_env
  )

  base_env_casefolded = { k.casefold(): v for k,v in base_env.items()}
  result_environment: dict[str, str] = {}

  for line in result.stdout.splitlines():
    if not line or line.startswith("=") or "=" not in line:
      continue

    name, value = line.split("=", 1)

    name_casefolded = name.casefold()
    if name_casefolded not in base_env_casefolded or base_env_casefolded[name_casefolded] != value:
      result_environment[name] = value

  return result_environment

def generate_cmake_presets_if_needed():
  # Check if our cmake presets file exists. If not - generate it.

  presets_file_path = os.path.join(project_root, "build", "cmake", "CMakeGeneratedPresets.json")
  if os.path.exists(presets_file_path):
    return

  print("\nGenerating CMake presets file (%s)..." % presets_file_path)

  compiler_path = select_compiler()
  ninja_path = select_ninja()

  common_cmake_vars: dict[str, str] = {
    "CMAKE_C_COMPILER": compiler_path,
    "CMAKE_CXX_COMPILER": compiler_path,
    "CMAKE_MAKE_PROGRAM": ninja_path,

    "GAME_INTERNAL_NAME": project_yaml["internal-name"],
    "GAME_VERSION": project_yaml["version"],
    "GAME_EXECUTABLE_TARGET": project_yaml["cmake"]["executable-target"],

    "MYGAMEENGINE_CMAKE_DIRECTORY": os.path.join(engine_root, "CMake"),

    "PYTHON_EXECUTABLE": sys.executable
  }

  development_build_profile_cmake_vars: dict[str, str] = {
    "CMAKE_BUILD_TYPE": "Debug",
    "GAME_BUILD_PROFILE": "development"
  }
  development_build_profile_cmake_binary_dir = os.path.join(build_dir, "cmake", "binary-dirs", "development")

  staging_build_profile_cmake_vars: dict[str, str] = {
    "CMAKE_BUILD_TYPE": "RelWithDebInfo",
    "GAME_BUILD_PROFILE": "staging"
  }
  staging_build_profile_cmake_binary_dir = os.path.join(build_dir, "cmake", "binary-dirs", "staging")

  release_build_profile_cmake_vars: dict[str, str] = {
    "CMAKE_BUILD_TYPE": "RelWithDebInfo",
    "GAME_BUILD_PROFILE": "release"
  }
  release_build_profile_cmake_binary_dir = os.path.join(build_dir, "cmake", "binary-dirs", "release")

  env_vars = construct_windows_kits_environment(find_vcvarsall())

  presets_json: dict[str, Any] = {}

  presets_json["version"] = 8
  presets_json["configurePresets"] = [
    {
      "hidden": True,
      "name": "__MGEINTERNAL__common_base",
      "generator": "Ninja",
      "cacheVariables": common_cmake_vars,
      "environment": env_vars
    },
    {
      "name": "development",
      "displayName": "DO NOT USE IN CLION",
      "inherits": ["__MGEINTERNAL__common_base"],
      "binaryDir": development_build_profile_cmake_binary_dir,
      "cacheVariables": development_build_profile_cmake_vars
    },
    {
      "name": "staging",
      "displayName": "DO NOT USE IN CLION",
      "inherits": ["__MGEINTERNAL__common_base"],
      "binaryDir": staging_build_profile_cmake_binary_dir,
      "cacheVariables": staging_build_profile_cmake_vars
    },
    {
      "name": "release",
      "displayName": "DO NOT USE IN CLION",
      "inherits": ["__MGEINTERNAL__common_base"],
      "binaryDir": release_build_profile_cmake_binary_dir,
      "cacheVariables": release_build_profile_cmake_vars
    }
  ]
  presets_json["buildPresets"] = [
    {
      "name": "development",
      "displayName": "Development Build",
      "configurePreset": "development"
    },
    {
      "name": "staging",
      "displayName": "Staging Build",
      "configurePreset": "staging"
    },
    {
      "name": "release",
      "displayName": "Release Build",
      "configurePreset": "release"
    }
  ]

  if not os.path.exists(os.path.dirname(presets_file_path)):
    os.makedirs(os.path.dirname(presets_file_path))

  json.dump(presets_json, open(presets_file_path, "wt+", encoding="utf-8"), indent=2)

app = typer.Typer()

@app.command()
def build():
  touch_build_directory()
  generate_cmake_presets_if_needed()
  build_cmake()

@app.command()
def run():
  pass

if __name__ == "__main__":
  exit(app())
