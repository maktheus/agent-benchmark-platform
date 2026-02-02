import subprocess
from typing import List
from app.core.agents.tools.base import Tool, ToolParameter


class SearchFileTool(Tool):
    """Search for files in directory"""
    
    @property
    def name(self) -> str:
        return "search_file"
    
    @property
    def description(self) -> str:
        return "Search for files matching a pattern in the codebase"
    
    @property
    def parameters(self) -> List[ToolParameter]:
        return [
            ToolParameter(
                name="pattern",
                type="string",
                description="File pattern to search for (e.g., '*.py', 'test_*.py')",
                required=True
            ),
            ToolParameter(
                name="directory",
                type="string",
                description="Directory to search in (default: current directory)",
                required=False
            )
        ]
    
    async def execute(self, pattern: str, directory: str = ".") -> str:
        """Execute file search"""
        try:
            result = subprocess.run(
                ["find", directory, "-name", pattern, "-type", "f"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                files = result.stdout.strip().split("\n")
                files = [f for f in files if f]  # Remove empty lines
                
                if files:
                    return f"Found {len(files)} file(s):\n" + "\n".join(files[:20])
                else:
                    return f"No files found matching pattern: {pattern}"
            else:
                return f"Error searching files: {result.stderr}"
        except subprocess.TimeoutExpired:
            return "Search timed out after 10 seconds"
        except Exception as e:
            return f"Error: {str(e)}"


class ReadFileTool(Tool):
    """Read file contents"""
    
    @property
    def name(self) -> str:
        return "read_file"
    
    @property
    def description(self) -> str:
        return "Read the contents of a file"
    
    @property
    def parameters(self) -> List[ToolParameter]:
        return [
            ToolParameter(
                name="file_path",
                type="string",
                description="Path to the file to read",
                required=True
            ),
            ToolParameter(
                name="start_line",
                type="integer",
                description="Start line number (1-indexed, optional)",
                required=False
            ),
            ToolParameter(
                name="end_line",
                type="integer",
                description="End line number (1-indexed, optional)",
                required=False
            )
        ]
    
    async def execute(self, file_path: str, start_line: int = None, end_line: int = None) -> str:
        """Execute file read"""
        try:
            with open(file_path, 'r') as f:
                lines = f.readlines()
            
            if start_line is not None or end_line is not None:
                start = (start_line - 1) if start_line else 0
                end = end_line if end_line else len(lines)
                lines = lines[start:end]
            
            content = ''.join(lines)
            
            # Limit output size
            if len(content) > 10000:
                content = content[:10000] + "\n... (truncated)"
            
            return f"File: {file_path}\n```\n{content}\n```"
        except FileNotFoundError:
            return f"Error: File not found: {file_path}"
        except Exception as e:
            return f"Error reading file: {str(e)}"


class EditFileTool(Tool):
    """Edit file contents"""
    
    @property
    def name(self) -> str:
        return "edit_file"
    
    @property
    def description(self) -> str:
        return "Edit a file by replacing specific lines"
    
    @property
    def parameters(self) -> List[ToolParameter]:
        return [
            ToolParameter(
                name="file_path",
                type="string",
                description="Path to the file to edit",
                required=True
            ),
            ToolParameter(
                name="start_line",
                type="integer",
                description="Start line number to replace (1-indexed)",
                required=True
            ),
            ToolParameter(
                name="end_line",
                type="integer",
                description="End line number to replace (1-indexed)",
                required=True
            ),
            ToolParameter(
                name="new_content",
                type="string",
                description="New content to insert",
                required=True
            )
        ]
    
    async def execute(self, file_path: str, start_line: int, end_line: int, new_content: str) -> str:
        """Execute file edit"""
        try:
            # Read file
            with open(file_path, 'r') as f:
                lines = f.readlines()
            
            # Validate line numbers
            if start_line < 1 or end_line > len(lines) or start_line > end_line:
                return f"Error: Invalid line numbers. File has {len(lines)} lines."
            
            # Replace lines
            before = lines[:start_line - 1]
            after = lines[end_line:]
            new_lines = new_content.split('\n')
            new_lines = [line + '\n' for line in new_lines]
            
            # Write file
            with open(file_path, 'w') as f:
                f.writelines(before + new_lines + after)
            
            return f"✅ Successfully edited {file_path} (lines {start_line}-{end_line})"
        except FileNotFoundError:
            return f"Error: File not found: {file_path}"
        except Exception as e:
            return f"Error editing file: {str(e)}"


class RunTestTool(Tool):
    """Run tests"""
    
    @property
    def name(self) -> str:
        return "run_test"
    
    @property
    def description(self) -> str:
        return "Run tests to verify changes"
    
    @property
    def parameters(self) -> List[ToolParameter]:
        return [
            ToolParameter(
                name="test_path",
                type="string",
                description="Path to test file or directory",
                required=True
            ),
            ToolParameter(
                name="test_name",
                type="string",
                description="Specific test name to run (optional)",
                required=False
            )
        ]
    
    async def execute(self, test_path: str, test_name: str = None) -> str:
        """Execute tests"""
        try:
            cmd = ["pytest", test_path, "-v", "--tb=short"]
            if test_name:
                cmd.extend(["-k", test_name])
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            output = result.stdout + result.stderr
            
            # Truncate if too long
            if len(output) > 5000:
                output = output[:5000] + "\n... (truncated)"
            
            if result.returncode == 0:
                return f"✅ Tests passed:\n{output}"
            else:
                return f"❌ Tests failed:\n{output}"
        except subprocess.TimeoutExpired:
            return "⚠️ Tests timed out after 60 seconds"
        except Exception as e:
            return f"Error running tests: {str(e)}"
