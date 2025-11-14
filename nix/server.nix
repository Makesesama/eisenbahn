{ pkgs, python3Packages }:

python3Packages.buildPythonApplication {
  pname = "eisenbahn-server";
  version = "0.1.0";

  src = ../server;

  format = "setuptools";

  propagatedBuildInputs = with python3Packages; [
    websockets
    rpi-gpio
  ];

  nativeBuildInputs = with python3Packages; [
    setuptools
  ];

  meta = with pkgs.lib; {
    description = "WebSocket server for controlling a miniature train on Raspberry Pi";
    license = licenses.mit;
    platforms = platforms.linux;
    mainProgram = "eisenbahn-server";
  };
}
