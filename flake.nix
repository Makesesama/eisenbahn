{
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  inputs.systems.url = "github:nix-systems/default";
  
  outputs =
    { nixpkgs, systems, ... }:
    let
      eachSystem = nixpkgs.lib.genAttrs (import systems);
      pkgsFor = eachSystem (
        system:
        import nixpkgs {
          localSystem = system;
        }
      );


      pythonPackages = system:
        p: with p; [
          python-lsp-server
          pylsp-mypy
          pyls-isort
          python-lsp-ruff

          pipx
          pip

          websockets
        ];
    in
    {
      devShells = eachSystem (system: {
        default = pkgsFor.${system}.mkShell {
          packages = with pkgsFor.${system}; [
            (python312.withPackages (pythonPackages system))
            ruff
          ];
        };
      });
    };
}
