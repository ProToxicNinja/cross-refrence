{ pkgs }: {
  deps = [
    pkgs.python311Full
    pkgs.python311Packages.pip
    pkgs.postgresql
    pkgs.nodejs_20
    pkgs.gcc
    pkgs.zlib
  ];
}
