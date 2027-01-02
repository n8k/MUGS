{
  description = "MUGS - Mostly Unified Gyrotron Simulator";

  # Follow the same nixpkgs as the host's NixOS flake so CI is all cache hits:
  #   nix flake lock --override-input nixpkgs <the host's nixpkgs ref>
  # (or change the branch below to the host's release).
  # After an update, check that only mugs itself is built:
  #   nix build --dry-run .#mugs-web .#image
  inputs.nixpkgs.url = "github:nixos/nixpkgs/nixos-26.11";

  outputs = { self, nixpkgs }:
    let
      inherit (nixpkgs) lib;
      systems = [ "aarch64-linux" "x86_64-linux" ];
      # matplotlib without its Tk backend: the app renders SVG with Agg, and dropping Tk
      # removes tcl, tk and tkinter (~23 MB) from the image. This variant is in
      # cache.nixos.org for both systems, so nothing is built from source.
      noTk = _: prev: {
        pythonPackagesExtensions = prev.pythonPackagesExtensions ++ [
          (_: pyPrev: { matplotlib = pyPrev.matplotlib.override { enableTk = false; }; })
        ];
      };
      forAllSystems = f: lib.genAttrs systems (system: f (import nixpkgs {
        inherit system;
        overlays = [ noTk ];
      }));

      # Only what the installed package needs, so doc, CI or test edits do not change the
      # package or the image (except the bibliography, which the web page cites from).
      pkgSrc = lib.fileset.toSource {
        root = ./.;
        fileset = lib.fileset.unions [ ./pyproject.toml ./src ./data/gyrotrons.toml
                                       ./docs/references.bib ./docs/inbox ];
      };

      libDeps = ps: with ps; [ numpy scipy matplotlib ];
      webDeps = ps: with ps; [ fastapi uvicorn jinja2 pydantic ];
      testDeps = ps: with ps; [ pytest pytest-xdist httpx ];

      # One Python environment for people and CI: library + web deps + test tools.
      pythonEnv = pkgs: pkgs.python3.withPackages (ps: libDeps ps ++ webDeps ps ++ testDeps ps);

      mkShellFor = pkgs: extra: pkgs.mkShell {
        packages = [ (pythonEnv pkgs) pkgs.ruff ] ++ extra;
        shellHook = ''
          export PYTHONPATH="$PWD/src''${PYTHONPATH:+:$PYTHONPATH}"
          export MPLBACKEND=Agg
        '';
      };
    in
    {
      packages = forAllSystems (pkgs: rec {
        # The library (and the mugs_web package, whose deps come with mugs-web below).
        # Tests run in checks.tests against the whole repo (the bibliography test reads docs/).
        mugs = pkgs.python3Packages.buildPythonPackage {
          pname = "mugs";
          version = "0.9.7";
          pyproject = true;
          src = pkgSrc;
          build-system = [ pkgs.python3Packages.setuptools ];
          dependencies = libDeps pkgs.python3Packages;
          # The catalogue (R20) and the bibliography (the web page's numbered sources) ship
          # inside the package: the installed CLI and the web image have no repository to
          # read data/gyrotrons.toml or docs/references.bib from.
          postPatch = ''
            cp data/gyrotrons.toml src/mugs/gyrotrons.toml
            shopt -s nullglob
            cat docs/references.bib docs/inbox/*.bib > src/mugs/references.bib
          '';
          doCheck = false;
          pythonImportsCheck = [ "mugs" "mugs.chain" ];
          # Fail the build, not the deploy, if the packaged catalogue cannot be read
          # (postFixup: buildPythonPackage skips install checks when doCheck is false).
          postFixup = ''
            (cd "$(mktemp -d)" && PYTHONPATH="$out/${pkgs.python3.sitePackages}:$PYTHONPATH" \
              ${pkgs.python3.interpreter} -c "from mugs import catalogue; print(len(catalogue.complete_presets()), 'presets from', catalogue.PATH)" && \
              PYTHONPATH="$out/${pkgs.python3.sitePackages}:$PYTHONPATH" \
              ${pkgs.python3.interpreter} -c "from mugs import bibliography as b; n = len(b.entries()); assert n, 'no bibliography'; print(n, 'references')")
          '';
        };

        # The web app: `mugs-web` serves on HOST:PORT; `mugs-web-health` is the container
        # health check (the image has no curl).
        mugs-web =
          let
            python = pkgs.python3.withPackages (ps: [ mugs ] ++ webDeps ps);
          in
          pkgs.runCommand "mugs-web" { meta.mainProgram = "mugs-web"; } ''
            mkdir -p $out/bin
            cat > $out/bin/mugs-web <<EOF
            #!${pkgs.runtimeShell}
            exec ${python}/bin/python -m mugs_web "\$@"
            EOF
            cat > $out/bin/mugs-web-health <<EOF
            #!${pkgs.runtimeShell}
            exec ${python}/bin/python -m mugs_web.health
            EOF
            chmod +x $out/bin/*
          '';

        # Batch CLI for the EliteDesk (M5): `nix run .#mugs-cli -- sweep FILE --out DIR`.
        # Records carry the flake's git commit (with "-dirty" for uncommitted changes).
        # A separate package, so the commit does not change `mugs` or the image.
        mugs-cli =
          let
            python = pkgs.python3.withPackages (ps: [ mugs ]);
            commit = self.rev or (self.dirtyRev or "unknown");
          in
          pkgs.runCommand "mugs-cli" { meta.mainProgram = "mugs"; } ''
            mkdir -p $out/bin
            cat > $out/bin/mugs <<EOF
            #!${pkgs.runtimeShell}
            export MUGS_GIT_COMMIT="\''${MUGS_GIT_COMMIT:-${commit}}"
            export MPLBACKEND=Agg
            exec ${python}/bin/python -m mugs "\$@"
            EOF
            chmod +x $out/bin/mugs
          '';

        # A script that streams the image tar to stdout (run it; do not `docker load` the
        # path). Built for the system it is evaluated on: .#image on the Pi is the aarch64
        # image both tiers run.
        image = pkgs.dockerTools.streamLayeredImage {
          name = "mugs-web";
          tag = "latest"; # the pipeline pushes it under the commit SHA
          contents = [ mugs-web ];
          extraCommands = "mkdir -m 1777 tmp";
          config = {
            Cmd = [ "${mugs-web}/bin/mugs-web" ];
            User = "65534:65534";
            Env = [
              "HOST=0.0.0.0"
              "PORT=8000"
              "HOME=/tmp"
              "MPLCONFIGDIR=/tmp/matplotlib"
              "MPLBACKEND=Agg"
            ];
            ExposedPorts."8000/tcp" = { };
            Healthcheck = {
              Test = [ "CMD" "${mugs-web}/bin/mugs-web-health" ];
              Interval = 30000000000;
              Timeout = 10000000000;
              StartPeriod = 30000000000;
              Retries = 3;
            };
          };
        };

        default = mugs;
      });

      devShells = forAllSystems (pkgs: {
        # `nix develop` for people: src/ on PYTHONPATH so examples and the app run in place
        # (python -m mugs_web).
        default = mkShellFor pkgs [ ];
        # `nix develop .#ci`: what Woodpecker runs, plus the image tools (no Docker socket),
        # and git for the bibliography step's vanished-keys check.
        ci = mkShellFor pkgs (with pkgs; [ skopeo trivy curl openssl git ]);
      });

      # `nix flake check`: the whole test suite in the sandbox, and both packages built.
      checks = forAllSystems (pkgs:
        let
          system = pkgs.stdenv.hostPlatform.system;
        in
        {
          tests = pkgs.runCommand "mugs-tests" { nativeBuildInputs = [ (pythonEnv pkgs) ]; } ''
            cp -r ${self}/. . && chmod -R u+w .
            export HOME=$TMPDIR MPLBACKEND=Agg PYTHONPATH=$PWD/src
            pytest -q -p no:cacheprovider
            touch $out
          '';
          inherit (self.packages.${system}) mugs mugs-web;
        });
    };
}
