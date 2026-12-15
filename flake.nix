{
  description = "MUGS - Mostly Unified Gyrotron Simulator";

  # Follow the same nixpkgs as the host's NixOS flake so CI is all cache hits:
  #   nix flake lock --override-input nixpkgs <the host's nixpkgs ref>
  # (or change the branch below to the host's release).
  inputs.nixpkgs.url = "github:nixos/nixpkgs/nixos-26.11";

  outputs = { self, nixpkgs }:
    let
      systems = [ "aarch64-linux" "x86_64-linux" ];
      forAllSystems = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});

      # One Python environment for people and CI: library deps + test/lint tools.
      pythonEnv = pkgs: pkgs.python3.withPackages (ps: with ps; [
        numpy
        scipy
        matplotlib
        pytest
      ]);
    in
    {
      packages = forAllSystems (pkgs: rec {
        mugs = pkgs.python3Packages.buildPythonPackage {
          pname = "mugs";
          version = "0.0.1";
          pyproject = true;
          src = ./.;
          build-system = [ pkgs.python3Packages.setuptools ];
          dependencies = with pkgs.python3Packages; [ numpy scipy matplotlib ];
          nativeCheckInputs = [ pkgs.python3Packages.pytestCheckHook ];
          pythonImportsCheck = [ "mugs" ];
        };
        default = mugs;
      });

      devShells = forAllSystems (pkgs: {
        # `nix develop` for people: src/ on PYTHONPATH so examples run in place.
        default = pkgs.mkShell {
          packages = [ (pythonEnv pkgs) pkgs.ruff ];
          shellHook = ''
            export PYTHONPATH="$PWD/src''${PYTHONPATH:+:$PYTHONPATH}"
            export MPLBACKEND=Agg
          '';
        };
        # `nix develop .#ci`: exactly what Woodpecker runs (pytest finds src/ via pyproject).
        ci = pkgs.mkShell {
          packages = [ (pythonEnv pkgs) pkgs.ruff ];
          shellHook = ''
            export PYTHONPATH="$PWD/src''${PYTHONPATH:+:$PYTHONPATH}"
            export MPLBACKEND=Agg
          '';
        };
      });

      # `nix flake check` builds the package, which runs the test suite in the sandbox.
      checks = forAllSystems (pkgs: {
        mugs = self.packages.${pkgs.stdenv.hostPlatform.system}.mugs;
      });
    };
}
