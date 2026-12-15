# Releasing

The website and the firmware are built by GitHub Actions (`.github/workflows/publish.yml`).

## One-time setup

1. Create the repository `LogiCasa/esp-alarm-controller` on GitHub and push this folder to `main`.
2. **Settings → Pages → Build and deployment → Source: GitHub Actions.**
3. Check that `project.json` has the right `repo` (`owner/name`) and `ref`.
   - While testing, `ref` is `main`. Users who take control then follow `main`.
   - For production, set `"ref": "auto"`. The configs then point to the tag `v<version>`, so users only receive a release when they choose to update.

## Publishing a new version

1. Change the code in `src/`.
2. Bump `version` in `project.json`.
3. Run `python tools/build_yaml.py` and commit the generated `esp-alarm-ethernet.yaml`.
4. If you renamed or removed a Home Assistant entity on purpose, run `python tools/check_entities.py --update` and mention it in the release notes.
5. Push to `main`. The website now shows the new firmware.
6. Create the tag: `git tag v0.1.0 && git push origin v0.1.0` (the tag must match `version`). This also creates a GitHub release with the firmware files.

## Before the first public release

- Test on a real board: install via the website, take control in ESPHome Builder, check every zone, AUX input and relay in Home Assistant.
- Set `"ref": "auto"` in `project.json`, rebuild, and tag the release.
- Check the size of the compiled firmware: the app partition is 1.75 MB.
