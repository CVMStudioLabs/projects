# CVM Studio projects

Download the files used in CVM Studio episodes. Each project page has a
permanent address, and each download has its own version independent of Studio.

| Episode | Project | Build |
| --- | --- | --- |
| 005 | [Pico 2 thermometer](https://cvmstudio.org/projects/005-thermometer/) | [C and BASIC sources](005-thermometer/) · [All downloads](https://github.com/CVMStudioLabs/projects/releases) |
| 006 | [Thermometer power management](https://cvmstudio.org/projects/006-power-management/) | [Latch, dedicated firmware and optional A1 board](006-power-management/) |

Start on USB, then hold the button to read on batteries. The four-transistor latch
is a separate experiment. Read the [guide](005-thermometer/README.md)
before flashing a board. Use the named viewer ZIP in Releases. GitHub's
automatic source archives contain the whole repository.

## Preparing a project

Use a three-digit episode number and lowercase slug. Add README.md, a printable
README.pdf, a project-qr.png pointing to the permanent HTTPS page, and an
episode.json following the 005 example. List only reviewed viewer files.
Use enclosure/ for approved STL or STEP files and printing instructions.
Keep renders, footage, personal settings, unreviewed CAD and credentials out
of this repository. Inspect metadata and rights before adding new assets.

The packager uses Python 3.11+ and the standard library. Run from a clean
checkout of the reviewed main commit.

```sh
python3 test_package.py
python3 package.py 005-thermometer
python3 package.py 006-power-management
```

Each tag has a fresh output directory. Inspect the ZIP and checksum. CI
also tests both extracted Studio projects in Debug and Release with
the pinned Linux tools and Pico USB fixture. See .github/workflows/projects.yml
for the corresponding local commands.

## Publishing a version

Bump the episode version for any change to a published download. For
example, publish the hold-to-read prototype with the commands below, replacing the
tag and title for subsequent versions. Omit --prerelease for a final project.

```sh
tag=005-thermometer-v0.2.0
gh release create "$tag" build/"$tag"/* --target "$(git rev-parse HEAD)" --draft --prerelease --title "005 • Pico 2 thermometer v0.2.0" --notes-file 005-thermometer/README.md
gh release edit "$tag" --draft=false
```

Review the draft assets before publishing. Download the published ZIP,
verify its SHA-256 and copy download.json to the website catalog. Keep
earlier tags intact so a viewer can reproduce an older episode. Use the
stable page URL in the video description, on screen and in the pinned comment.

The MIT license covers the project materials. See the firmware folder
for third-party notices.
