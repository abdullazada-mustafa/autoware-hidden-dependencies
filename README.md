# Hidden dependencies in Autoware Core

A 2025 study of software supply chain security in autonomous vehicles ([Haque et al., arXiv:2509.16899](https://arxiv.org/abs/2509.16899)) ran dependency scanners on Autoware Core. Semgrep's supply chain scan reported **zero** scanned dependencies, and no vulnerable libraries were found.

The most likely reason is that Autoware Core is built on ROS 2 (the Robot Operating System), which lists each package's dependencies in a `package.xml` file. [Semgrep's documentation](https://docs.semgrep.dev/semgrep-supply-chain/requirements-and-feature-support) lists the file formats its supply chain scan supports, and `package.xml` is not one of them. I ran Semgrep myself to test this, and the result supports it (see [Semgrep test](#semgrep-test)).

This small script reads every `package.xml` in Autoware Core and counts what is actually declared.

## How to run

```
git clone --depth 1 https://github.com/autowarefoundation/autoware_core.git
python count_deps.py autoware_core
```

The script needs only Python 3, with no extra packages. It prints a summary and saves the full list to `dependencies.csv`.

## Result

Run on: December 21, 2026, Autoware Core commit [`97da233`](https://github.com/autowarefoundation/autoware_core/commit/97da2335e75753f0b3fd57e0f4b8b837b3fb0cbe) (December 18, 2026)

Packages: **75**

| | All dependencies | Runtime only |
|---|---|---|
| Different dependencies declared | 200 | **171** |
| From outside this repository | 134 | **107** |
| Not part of Autoware at all | 106 | **81** |

### The version from the time of the study

The study came out in September 2025, and Autoware Core has grown since then. The same script on commit [`6330e8a`](https://github.com/autowarefoundation/autoware_core/commit/6330e8aca4dc4eeb578cfd1b6fa35175e73d07c4) (September 20, 2025) gives:

Packages: **65**

| | All dependencies | Runtime only |
|---|---|---|
| Different dependencies declared | 163 | **141** |
| From outside this repository | 104 | **83** |
| Not part of Autoware at all | 76 | **57** |

The study does not say which commit it scanned, so this is the closest version by date.

## Semgrep test

On December 23, 2026, I ran Semgrep 1.190.0 on the same commit (`97da233`):

```
semgrep ci --supply-chain --dry-run
```

| | |
|---|---|
| Dependency files Semgrep recognized | **2**, both `setup.py` |
| `package.xml` files it recognized | **0** of 75 |
| Dependencies it read | **0** |
| Findings | 0 |

It also did not read the two `setup.py` files, because resolving them needs the `--allow-local-builds` option, which was off. Those two files only list `setuptools`, so reading them would not change the picture. The relevant part of the output is in `semgrep_output_excerpt.json`.

**Check that the scanner works:** I ran the same command on a small test project with one line in `requirements.txt` (`requests==2.19.0`, an old version of a Python library). Semgrep scanned that file and reported 5 known vulnerabilities. So the scanner was working, and the zero above comes from Autoware Core and not from my setup.

This supports the explanation above, but it does not prove what happened in the study, because the study does not say which commit it scanned and may have used a different Semgrep version or settings.

## What counts as a dependency

**Runtime only** counts the `depend` and `exec_depend` tags: what a package needs when it runs in the vehicle. This is the number that matters most for security.

**All dependencies** counts every name in a `depend`, `build_depend`, `build_export_depend`, `exec_depend`, `test_depend`, `buildtool_depend`, `buildtool_export_depend` or `doc_depend` tag. This includes system libraries (such as Boost, Eigen and the Point Cloud Library), ROS packages and build tools.

## Next steps

1. Map each dependency to the real Ubuntu or Python package behind it, the same way `rosdep` does.
2. Check those packages against known vulnerabilities.
3. Rank the vulnerable ones by how close they are to safety-critical code such as steering and braking.
