import pytest
from app.core.agents.tools.basic_tools import SearchFileTool, ReadFileTool, EditFileTool
import tempfile
import os


@pytest.mark.asyncio
async def test_search_file_tool():
    """Test search file tool"""
    tool = SearchFileTool()
    
    # Create temp directory with test files
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create test files
        open(os.path.join(tmpdir, "test.py"), "w").close()
        open(os.path.join(tmpdir, "test2.py"), "w").close()
        open(os.path.join(tmpdir, "readme.md"), "w").close()
        
        # Search for Python files
        result = await tool.execute(pattern="*.py", directory=tmpdir)
        
        assert "test.py" in result
        assert "test2.py" in result
        assert "readme.md" not in result


@pytest.mark.asyncio
async def test_read_file_tool():
    """Test read file tool"""
    tool = ReadFileTool()
    
    # Create temp file
    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt") as f:
        f.write("Line 1\nLine 2\nLine 3\n")
        temp_path = f.name
    
    try:
        # Read entire file
        result = await tool.execute(file_path=temp_path)
        assert "Line 1" in result
        assert "Line 2" in result
        assert "Line 3" in result
        
        # Read specific lines
        result = await tool.execute(file_path=temp_path, start_line=2, end_line=2)
        assert "Line 2" in result
        assert "Line 1" not in result
    finally:
        os.unlink(temp_path)


@pytest.mark.asyncio
async def test_edit_file_tool():
    """Test edit file tool"""
    tool = EditFileTool()
    
    # Create temp file
    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt") as f:
        f.write("Line 1\nLine 2\nLine 3\n")
        temp_path = f.name
    
    try:
        # Edit line 2
        result = await tool.execute(
            file_path=temp_path,
            start_line=2,
            end_line=2,
            new_content="Modified Line 2"
        )
        
        assert "Successfully edited" in result
        
        # Verify edit
        with open(temp_path, "r") as f:
            content = f.read()
            assert "Modified Line 2" in content
            assert "Line 1" in content
            assert "Line 3" in content
    finally:
        os.unlink(temp_path)
