# Copyright (c) 2025 ByteDance Ltd. and/or its affiliates
# SPDX-License-Identifier: MIT
"""
Tests for XMLEditTool functionality.
"""
import os
from pathlib import Path
import pytest
from lxml import etree
from trae_agent.tools.xml_edit_tool import XMLEditTool
from trae_agent.tools.base import ToolCallArguments

TEST_XML_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "test_sample.xml"))

SAMPLE_XML = """
<root>
  <user id="1">Alice</user>
  <user id="2">Bob</user>
  <config>
    <database host="localhost" port="3306"/>
  </config>
</root>
"""

def setup_module(module):
    Path(TEST_XML_PATH).write_text(SAMPLE_XML)

def teardown_module(module):
    if Path(TEST_XML_PATH).exists():
        Path(TEST_XML_PATH).unlink()

def test_view_whole_xml():
    tool = XMLEditTool()
    args = ToolCallArguments({
        "operation": "view",
        "file_path": TEST_XML_PATH,
    })
    import asyncio
    result = asyncio.run(tool.execute(args))
    assert "<root>" in result.output


def test_view_xpath():
    tool = XMLEditTool()
    args = ToolCallArguments({
        "operation": "view",
        "file_path": TEST_XML_PATH,
        "xpath": "/root/user[@id='1']"
    })
    import asyncio
    result = asyncio.run(tool.execute(args))
    assert "Alice" in result.output


def test_set_node_text():
    tool = XMLEditTool()
    args = ToolCallArguments({
        "operation": "set",
        "file_path": TEST_XML_PATH,
        "xpath": "/root/user[@id='2']",
        "value": "Robert"
    })
    import asyncio
    result = asyncio.run(tool.execute(args))
    assert "Successfully updated" in result.output
    # Confirm change
    tree = etree.parse(TEST_XML_PATH)
    assert tree.xpath("/root/user[@id='2']")[0].text == "Robert"


def test_set_attribute():
    tool = XMLEditTool()
    args = ToolCallArguments({
        "operation": "set",
        "file_path": TEST_XML_PATH,
        "xpath": "/root/config/database",
        "attribute": "host",
        "value": "db.example.com"
    })
    import asyncio
    result = asyncio.run(tool.execute(args))
    assert "Successfully updated" in result.output
    tree = etree.parse(TEST_XML_PATH)
    assert tree.xpath("/root/config/database")[0].get("host") == "db.example.com"


def test_add_node():
    tool = XMLEditTool()
    args = ToolCallArguments({
        "operation": "add",
        "file_path": TEST_XML_PATH,
        "xpath": "/root",
        "value": "newuser"
    })
    import asyncio
    result = asyncio.run(tool.execute(args))
    assert "Successfully added" in result.output
    tree = etree.parse(TEST_XML_PATH)
    assert tree.xpath("/root/newuser")


def test_add_attribute():
    tool = XMLEditTool()
    args = ToolCallArguments({
        "operation": "add",
        "file_path": TEST_XML_PATH,
        "xpath": "/root/user[@id='1']",
        "attribute": "role",
        "value": "admin"
    })
    import asyncio
    result = asyncio.run(tool.execute(args))
    assert "Successfully added" in result.output
    tree = etree.parse(TEST_XML_PATH)
    assert tree.xpath("/root/user[@id='1']")[0].get("role") == "admin"


def test_remove_node():
    tool = XMLEditTool()
    args = ToolCallArguments({
        "operation": "remove",
        "file_path": TEST_XML_PATH,
        "xpath": "/root/user[@id='2']"
    })
    import asyncio
    result = asyncio.run(tool.execute(args))
    assert "Successfully removed" in result.output
    tree = etree.parse(TEST_XML_PATH)
    assert not tree.xpath("/root/user[@id='2']")


def test_remove_attribute():
    tool = XMLEditTool()
    args = ToolCallArguments({
        "operation": "remove",
        "file_path": TEST_XML_PATH,
        "xpath": "/root/config/database",
        "attribute": "port"
    })
    import asyncio
    result = asyncio.run(tool.execute(args))
    assert "Successfully removed" in result.output
    tree = etree.parse(TEST_XML_PATH)
    assert tree.xpath("/root/config/database")[0].get("port") is None
