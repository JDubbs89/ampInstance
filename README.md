# Local AMP instance

This folder contains a local AMP Generic Module template for the Linux dedicated
server. It launches `fighter_server.x86_64` through `run.sh`, passing AMP's port,
input-delay, and arena settings through to the game.

The public [AMPTemplates README](https://github.com/CubeCoders/AMPTemplates/blob/main/README.md)
requires shared templates to launch actual executables rather than shell scripts.
This wrapper package is intended for local AMP configuration, not submission to
that repository.

## Build the server

From the project root, export the Linux server:

```sh
godot --headless --path . --export-release "Linux Server" build/server/fighter_server.x86_64
```

## Add the template to AMP

On the AMP host, copy these five template files into the ADS deployment templates
directory:

```text
fighter.kvp
fighterconfig.json
fightermetaconfig.json
fighterports.json
fighterupdates.json
```

Use the directory name `LOCAL-fragnock-main` under
`Plugins/ADSModule/DeploymentTemplates/`. In ADS, fetch local templates and create
the `LOCAL/fragnock:main` application.

## Upload the server files

In the new instance's File Manager, open its `fighter/` directory and upload both:

- `run.sh` from this folder
- `fighter_server.x86_64` from `build/server/`

Run the instance's **Update** action once to set the server executable flag, or
make `fighter_server.x86_64` executable manually. `run.sh` also sets that flag at
startup if needed.

The instance exposes UDP port 7777 by default. Allow and forward that port as
needed. Input delay and starting arena are configurable in AMP's application
settings; players can still change the arena in the lobby.

To try the launcher outside AMP, put the server binary beside `run.sh` and run:

```sh
./run.sh --port=7777 --delay=2 --arena=auto
```
