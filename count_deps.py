"""
count_deps.py
Counts the dependencies that Autoware Core declares in its ROS package files
(package.xml), the files that standard dependency scanners do not read.

Usage:
    python count_deps.py path/to/autoware_core
"""

import sys
import csv
import pathlib
import xml.etree.ElementTree as ET
from collections import Counter

# Every tag that a ROS 2 package.xml file can use to declare a dependency.
DEPENDENCY_TAGS = [
    "depend",
    "build_depend",
    "build_export_depend",
    "exec_depend",
    "test_depend",
    "buildtool_depend",
    "buildtool_export_depend",
    "doc_depend",
]


# The tags for things the package needs when it RUNS inside the car.
# (Test, build and documentation tools are left out: they never run in the car.)
RUNTIME_TAGS = ["depend", "exec_depend"]


def read_package(path, tags):
    """Read one package.xml and return its name and the dependencies in the given tags."""
    root = ET.parse(path).getroot()
    name = root.findtext("name").strip()
    deps = set()
    for tag in tags:
        for element in root.findall(tag):
            deps.add(element.text.strip())
    return name, deps


def summarize(package_files, tags):
    """Count dependencies for one set of tags. Returns (packages, usage counter)."""
    packages = {}
    for path in package_files:
        name, deps = read_package(path, tags)
        packages[name] = deps
    usage = Counter()
    for deps in packages.values():
        usage.update(deps)
    return packages, usage


def main():
    if len(sys.argv) != 2:
        print("Usage: python count_deps.py path/to/autoware_core")
        sys.exit(1)

    repo = pathlib.Path(sys.argv[1])
    package_files = sorted(repo.rglob("package.xml"))

    # 1. Read every package.xml twice: once for ALL dependencies, once for RUNTIME only.
    packages, usage = summarize(package_files, DEPENDENCY_TAGS)
    _, runtime_usage = summarize(package_files, RUNTIME_TAGS)
    inside_repo = set(packages)                  # packages that live in this repository

    # 2. Print both summaries.
    print(f"Packages (package.xml files): {len(packages)}")
    print()
    for label, counts in [("ALL dependencies (incl. test and build tools)", usage),
                          ("RUNTIME dependencies (what runs in the car)", runtime_usage)]:
        deps = set(counts)
        outside_repo = deps - inside_repo
        outside_autoware = {d for d in outside_repo if not d.startswith("autoware")}
        print(label)
        print(f"  Different dependencies declared:        {len(deps)}")
        print(f"    of which come from outside this repo: {len(outside_repo)}")
        print(f"    of which are not Autoware at all:     {len(outside_autoware)}")
        print()

    all_deps = set(usage)
    outside_autoware = {d for d in all_deps - inside_repo if not d.startswith("autoware")}
    print("Most used dependencies from outside Autoware:")
    for name, count in Counter({d: usage[d] for d in outside_autoware}).most_common(10):
        print(f"  {name:30s} used by {count} packages")

    # 4. Save the full list so it can be checked later.
    with open("dependencies.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["dependency", "used_by_packages", "runtime", "inside_repo", "autoware"])
        for name in sorted(all_deps):
            writer.writerow([name, usage[name], name in runtime_usage,
                             name in inside_repo, name.startswith("autoware")])
    print()
    print("Full list saved to dependencies.csv")


if __name__ == "__main__":
    main()
