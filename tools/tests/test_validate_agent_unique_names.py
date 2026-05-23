import pytest
import tempfile
import os
from tools.validate_agent_unique_names import parse_frontmatter, find_agent_files, main


def test_parse_frontmatter_valid():
    content = """---
name: test-agent
description: A test agent
---
# Content
"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
        f.write(content)
        fpath = f.name
    try:
        result = parse_frontmatter(fpath)
        assert result is not None
        assert result['name'] == 'test-agent'
        assert result['description'] == 'A test agent'
    finally:
        os.unlink(fpath)


def test_parse_frontmatter_no_frontmatter():
    content = "Just a markdown file without frontmatter."
    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
        f.write(content)
        fpath = f.name
    try:
        result = parse_frontmatter(fpath)
        assert result is None
    finally:
        os.unlink(fpath)


def test_find_agent_files():
    import tempfile
    import shutil
    tmpdir = tempfile.mkdtemp()
    agent_dir = os.path.join(tmpdir, 'agents')
    os.makedirs(agent_dir)
    file1 = os.path.join(agent_dir, 'agent1.md')
    with open(file1, 'w') as f:
        f.write("---\nname: agent1\n---\nContent")
    file2 = os.path.join(agent_dir, 'agent2.md')
    with open(file2, 'w') as f:
        f.write("---\nname: agent2\n---\nContent")
    file3 = os.path.join(agent_dir, 'no_frontmatter.md')
    with open(file3, 'w') as f:
        f.write("No frontmatter")
    try:
        results = list(find_agent_files(tmpdir))
        # Should only find two files with name
        assert len(results) == 2
        paths = [r[0] for r in results]
        assert file1 in paths
        assert file2 in paths
    finally:
        shutil.rmtree(tmpdir)


def test_main_detects_duplicates():
    import tempfile
    import shutil
    tmpdir = tempfile.mkdtemp()
    agent_dir = os.path.join(tmpdir, 'agents')
    os.makedirs(agent_dir)
    file1 = os.path.join(agent_dir, 'agent1.md')
    with open(file1, 'w') as f:
        f.write("---\nname: same-name\n---\nContent")
    file2 = os.path.join(agent_dir, 'agent2.md')
    with open(file2, 'w') as f:
        f.write("---\nname: same-name\n---\nContent")
    try:
        duplicates = main(tmpdir)
        assert 'same-name' in duplicates
        assert len(duplicates['same-name']) == 2
    finally:
        shutil.rmtree(tmpdir)


def test_main_no_duplicates():
    import tempfile
    import shutil
    tmpdir = tempfile.mkdtemp()
    agent_dir = os.path.join(tmpdir, 'agents')
    os.makedirs(agent_dir)
    file1 = os.path.join(agent_dir, 'agent1.md')
    with open(file1, 'w') as f:
        f.write("---\nname: unique1\n---\nContent")
    file2 = os.path.join(agent_dir, 'agent2.md')
    with open(file2, 'w') as f:
        f.write("---\nname: unique2\n---\nContent")
    try:
        duplicates = main(tmpdir)
        assert len(duplicates) == 0
    finally:
        shutil.rmtree(tmpdir)
