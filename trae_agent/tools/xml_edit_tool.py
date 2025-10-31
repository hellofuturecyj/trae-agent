"""
XML editing tool for structured XML file modifications.
"""

from pathlib import Path
from typing import override
from lxml import etree

from trae_agent.tools.base import Tool, ToolCallArguments, ToolError, ToolExecResult, ToolParameter

class XMLEditTool(Tool):
    """Tool for editing XML files using XPath expressions."""

    def __init__(self, model_provider: str | None = None) -> None:
        super().__init__(model_provider)

    @override
    def get_model_provider(self) -> str | None:
        return self._model_provider

    @override
    def get_name(self) -> str:
        return "xml_edit_tool"

    @override
    def get_description(self) -> str:
        return """Tool for editing XML files with XPath expressions
* Supports targeted modifications to XML structures using XPath syntax
* Operations: view, set, add, remove
* XPath examples: '/root/user[@id="1"]', '/config/database/host', '/items/item'
* Safe XML parsing and validation with detailed error messages
* Preserves XML formatting where possible

Operation details:
- `view`: Display XML content or specific nodes/attributes
- `set`: Update existing node text or attribute values at specified paths
- `add`: Add new nodes or attributes
- `remove`: Delete nodes or attributes at specified paths
"""

    @override
    def get_parameters(self) -> list[ToolParameter]:
        """Get the parameters for the XML edit tool."""
        return [
            ToolParameter(
                name="operation",
                type="string",
                description="The operation to perform on the XML file.",
                required=True,
                enum=["view", "set", "add", "remove"],
            ),
            ToolParameter(
                name="file_path",
                type="string",
                description="The full, ABSOLUTE path to the XML file to edit. You MUST combine the [Project root path] with the file's relative path to construct this. Relative paths are NOT allowed.",
                required=True,
            ),
            ToolParameter(
                name="xpath",
                type="string",
                description="XPath expression to specify the target location (e.g., '/users/user[@id=\"1\"]', '/config/database'). Required for set, add, and remove operations. Optional for view to show specific paths.",
                required=False,
            ),
            ToolParameter(
                name="value",
                type="string",
                description="The value to set or add. Required for set and add operations.",
                required=False,
            ),
            ToolParameter(
                name="attribute",
                type="string",
                description="Attribute name to set/add/remove. Optional. If provided, operates on the attribute instead of node text.",
                required=False,
            ),
            ToolParameter(
                name="pretty_print",
                type="boolean",
                description="Whether to format the XML output with proper indentation. Defaults to true.",
                required=False,
            ),
        ]

    @override
    async def execute(self, arguments: ToolCallArguments) -> ToolExecResult:
        """Execute the XML edit operation."""
        try:
            operation = str(arguments.get("operation", "")).lower()
            if not operation:
                return ToolExecResult(error="Operation parameter is required", error_code=-1)

            file_path_str = str(arguments.get("file_path", ""))
            if not file_path_str:
                return ToolExecResult(error="file_path parameter is required", error_code=-1)

            file_path = Path(file_path_str)
            if not file_path.is_absolute():
                return ToolExecResult(
                    error=f"File path must be absolute: {file_path}", error_code=-1
                )

            xpath_arg = arguments.get("xpath")
            if xpath_arg is not None and not isinstance(xpath_arg, str):
                return ToolExecResult(error="xpath parameter must be a string.", error_code=-1)

            value = arguments.get("value")
            attribute = arguments.get("attribute")
            pretty_print_arg = arguments.get("pretty_print", True)
            if not isinstance(pretty_print_arg, bool):
                return ToolExecResult(
                    error="pretty_print parameter must be a boolean.", error_code=-1
                )

            if operation == "view":
                return await self._view_xml(file_path, xpath_arg, pretty_print_arg)

            if not isinstance(xpath_arg, str):
                return ToolExecResult(
                    error=f"xpath parameter is required and must be a string for the '{operation}' operation.",
                    error_code=-1,
                )

            if operation in ["set", "add"]:
                if value is None:
                    return ToolExecResult(
                        error=f"A 'value' parameter is required for the '{operation}' operation.",
                        error_code=-1,
                    )
                if operation == "set":
                    return await self._set_xml_value(
                        file_path, xpath_arg, value, attribute, pretty_print_arg
                    )
                else:  # operation == "add"
                    return await self._add_xml_value(
                        file_path, xpath_arg, value, attribute, pretty_print_arg
                    )

            if operation == "remove":
                return await self._remove_xml_value(file_path, xpath_arg, attribute, pretty_print_arg)

            return ToolExecResult(
                error=f"Unknown operation: {operation}. Supported operations: view, set, add, remove",
                error_code=-1,
            )

        except Exception as e:
            return ToolExecResult(error=f"XML edit tool error: {str(e)}", error_code=-1)

    async def _load_xml_file(self, file_path: Path) -> etree._ElementTree:
        """Load and parse XML file."""
        if not file_path.exists():
            raise ToolError(f"File does not exist: {file_path}")
        try:
            parser = etree.XMLParser(remove_blank_text=True)
            tree = etree.parse(str(file_path), parser)
            return tree
        except Exception as e:
            raise ToolError(f"Invalid XML in file {file_path}: {str(e)}") from e

    async def _save_xml_file(self, file_path: Path, tree: etree._ElementTree, pretty_print: bool = True) -> None:
        """Save XML data to file."""
        try:
            tree.write(str(file_path), encoding="utf-8", pretty_print=pretty_print, xml_declaration=True)
        except Exception as e:
            raise ToolError(f"Error writing to file {file_path}: {str(e)}") from e

    async def _view_xml(self, file_path: Path, xpath_str: str | None, pretty_print: bool) -> ToolExecResult:
        """View XML file content or specific nodes/attributes."""
        tree = await self._load_xml_file(file_path)
        root = tree.getroot()
        if xpath_str:
            try:
                matches = root.xpath(xpath_str)
            except Exception as e:
                return ToolExecResult(error=f"Invalid XPath: {xpath_str} ({str(e)})", error_code=-1)
            if not matches:
                return ToolExecResult(output=f"No matches found for XPath: {xpath_str}")
            result_data = []
            for match in matches:
                if isinstance(match, etree._Element):
                    result_data.append(etree.tostring(match, pretty_print=pretty_print, encoding="unicode"))
                else:
                    result_data.append(str(match))
            output = "\n".join(result_data)
            return ToolExecResult(output=f"XPath '{xpath_str}' matches:\n{output}")
        else:
            output = etree.tostring(root, pretty_print=pretty_print, encoding="unicode")
            return ToolExecResult(output=f"XML content of {file_path}:\n{output}")

    async def _set_xml_value(self, file_path: Path, xpath_str: str, value: str, attribute: str | None, pretty_print: bool) -> ToolExecResult:
        """Set node text or attribute value at specified XPath."""
        tree = await self._load_xml_file(file_path)
        root = tree.getroot()
        matches = root.xpath(xpath_str)
        if not matches:
            return ToolExecResult(error=f"No matches found for XPath: {xpath_str}", error_code=-1)
        match_count = 0
        for match in matches:
            if isinstance(match, etree._Element):
                if attribute:
                    match.set(attribute, value)
                else:
                    match.text = value
                match_count += 1
        await self._save_xml_file(file_path, tree, pretty_print)
        return ToolExecResult(output=f"Successfully updated {match_count} location(s) at XPath '{xpath_str}' with value: {value}")

    async def _add_xml_value(self, file_path: Path, xpath_str: str, value: str, attribute: str | None, pretty_print: bool) -> ToolExecResult:
        """Add new node or attribute at specified XPath."""
        tree = await self._load_xml_file(file_path)
        root = tree.getroot()
        matches = root.xpath(xpath_str)
        if not matches:
            return ToolExecResult(error=f"Parent path not found: {xpath_str}", error_code=-1)
        match_count = 0
        for match in matches:
            if isinstance(match, etree._Element):
                if attribute:
                    match.set(attribute, value)
                    match_count += 1
                else:
                    # Add new element as child
                    new_elem = etree.Element(value)
                    match.append(new_elem)
                    match_count += 1
        await self._save_xml_file(file_path, tree, pretty_print)
        return ToolExecResult(output=f"Successfully added {match_count} element(s) at XPath '{xpath_str}'")

    async def _remove_xml_value(self, file_path: Path, xpath_str: str, attribute: str | None, pretty_print: bool) -> ToolExecResult:
        """Remove node or attribute at specified XPath."""
        tree = await self._load_xml_file(file_path)
        root = tree.getroot()
        matches = root.xpath(xpath_str)
        if not matches:
            return ToolExecResult(error=f"No matches found for XPath: {xpath_str}", error_code=-1)
        match_count = 0
        for match in matches:
            if isinstance(match, etree._Element):
                if attribute:
                    if attribute in match.attrib:
                        del match.attrib[attribute]
                        match_count += 1
                else:
                    parent = match.getparent()
                    if parent is not None:
                        parent.remove(match)
                        match_count += 1
        await self._save_xml_file(file_path, tree, pretty_print)
        return ToolExecResult(output=f"Successfully removed {match_count} element(s) at XPath '{xpath_str}'")
