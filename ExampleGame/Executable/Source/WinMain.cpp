#include <MyGameEngine/IntTypes.hpp>
#include <Windows.h>

extern uint GameMain();

int WINAPI WinMain(HINSTANCE hInstance, HINSTANCE hPrevInstance, LPSTR lpCmdLine, int nShowCmd) {
  (void) hInstance;
  (void) hPrevInstance;
  (void) lpCmdLine;
  (void) nShowCmd;

  return GameMain();
}
