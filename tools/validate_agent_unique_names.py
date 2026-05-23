#!/usr/bin/env python3
"""
Validate that all agent markdown files under plugins/ have unique 'name' fields in frontmatter.
Exits with non-zero if duplicates are found.
"""

import os
import sys
import re
from collections import defaultdict


def parse_frontmatter(filepath: str):
    """Extract YAML frontmatter from a markdown file and return as dict, or None."""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    # Match content between --- markers
    match = re.match(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
    if not match:
        return None
    yaml_text = match.group(1)
    # Minimal YAML parser: only extract lines of form 'key: value'
    frontmatter = {}
    for line in yaml_text.split('\n'):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if ':' in line:
            key, _, value = line.partition(':')
            key = key.strip()
            value = value.strip().strip('"\'')
            frontmatter[key] = value
    return frontmatter


def find_agent_files(root_dir: str = 'plugins'):
    """Yield paths of markdown files containing frontmatter with 'name' field."""
    for dirpath, _, filenames in os.walk(root_dir):
        for fname in filenames:
            if not fname.endswith('.md'):
                continue
            fpath = os.path.join(dirpath, fname)
            frontmatter = parse_frontmatter(fpath)
            if frontmatter and 'name' in frontmatter:
                yield fpath, frontmatter


def main(root_dir: str = 'plugins'):
    """Return list of (name, [filepaths]) for duplicate names."""
    seen = defaultdict(list)
    for fpath, frontmatter in find_agent_files(root_dir):
        name = frontmatter['name']
        seen[name].append(fpath)
    duplicates = {name: paths for name, paths in seen.items() if len(paths) > 1}
    return duplicates


if __name__ == '__main__':
    duplicates = main()
    if duplicates:
        print("Duplicate agent names found:")
        for name, paths in sorted(duplicates.items()):
            print(f"  {name}:")
            for p in paths:
                print(f"    - {p}")
        sys.exit(1)
    else:
        print("No duplicate agent names found.")
        sys.exit(0)
