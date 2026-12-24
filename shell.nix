{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {
  nativeBuildInputs = with pkgs; [
    gobject-introspection
    pkg-config
  ];

  packages = with pkgs; [
    blueprint-compiler

    gtk4
    libadwaita
    glib

    (python3.withPackages (ps: with ps; [
      pygobject3
    ]))
  ];
}