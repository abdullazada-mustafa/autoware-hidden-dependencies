# Hidden dependencies in Autoware Core

A 2025 study of software supply chain security in autonomous vehicles ([Haque et al., arXiv:2509.16899](https://arxiv.org/abs/2509.16899)) ran dependency scanners on Autoware Core. Semgrep's supply chain scan reported **zero** scanned dependencies, and no vulnerable libraries were found.

The most likely reason is that Autoware Core is built on ROS 2 (the Robot Operating System), which lists each package's dependencies in a `package.xml` file. [Semgrep's documentation](https://docs.semgrep.dev/semgrep-supply-chain/requirements-and-feature-support) lists the file formats its supply chain scan supports, and `package.xml` is not one of them. I have not yet rerun Semgrep to confirm this.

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

## What counts as a dependency

**Runtime only** counts the `depend` and `exec_depend` tags: what a package needs when it runs in the vehicle. This is the number that matters most for security.

**All dependencies** counts every name in a `depend`, `build_depend`, `build_export_depend`, `exec_depend`, `test_depend`, `buildtool_depend`, `buildtool_export_depend` or `doc_depend` tag. This includes system libraries (such as Boost, Eigen and the Point Cloud Library), ROS packages and build tools.

## Next steps

1. Map each dependency to the real Ubuntu or Python package behind it, the same way `rosdep` does.
2. Check those packages against known vulnerabilities.
3. Rank the vulnerable ones by how close they are to safety-critical code such as steering and braking.
