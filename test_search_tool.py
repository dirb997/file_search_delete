import os
from unittest.mock import patch
import pytest

# Import the functions from your script
from search_tool import search_files, main, get_file_size, process_file, process_files

def test_get_file_size(tmp_path):
    test_file = tmp_path / "size_test.txt"
    test_file.write_bytes(b"0123456789") 
    
    size_str = get_file_size(str(test_file))
    assert size_str == "10.0 B"

def test_search_files(tmp_path):
    # 1. Create a temporary folder structure
    (tmp_path / "subfolder").mkdir()
    
    # 2. Create dummy files
    (tmp_path / "steam_config.txt").write_text("data")
    (tmp_path / "subfolder" / "SteamApp.exe").write_text("data")
    (tmp_path / "subfolder" / "random_photo.png").write_text("data")
    
    # 3. Run search
    matches = search_files("steam", str(tmp_path))
    
    # 4. Assert correct files are found
    assert len(matches) == 2
    assert any("steam_config.txt" in match for match in matches)
    assert any("SteamApp.exe" in match for match in matches)
    assert not any("random_photo.png" in match for match in matches)

def test_search_files_no_match(tmp_path):
    (tmp_path / "document.pdf").write_text("data")
    matches = search_files("unknown_term", str(tmp_path))
    assert len(matches) == 0

def test_process_file_dry_run(tmp_path):
    test_file = tmp_path / "dry_run_test.txt"
    test_file.write_text("data")
    
    # Dry run should not delete the file
    result = process_file(str(test_file), mode="trash", dry_run=True)
    assert result is True
    assert test_file.exists()

def test_process_file_permanent_deletion(tmp_path):
    test_file = tmp_path / "permanent_delete_test.txt"
    test_file.write_text("data")
    
    # Permanent deletion should remove the file
    result = process_file(str(test_file), mode="permanent", dry_run=False)
    assert result is True
    assert not test_file.exists()

def test_process_file_expands_user_path(tmp_path, monkeypatch):
    test_file = tmp_path / "expanded_path.txt"
    test_file.write_text("data")
    monkeypatch.setenv("HOME", str(tmp_path))

    result = process_file("~/expanded_path.txt", mode="permanent")

    assert result is True
    assert not test_file.exists()

def test_process_file_rejects_invalid_mode(tmp_path):
    test_file = tmp_path / "invalid_mode.txt"
    test_file.write_text("data")

    result = process_file(str(test_file), mode="unsupported")

    assert result is False
    assert test_file.exists()

@patch("search_tool.send2trash")
def test_process_file_trash(mock_send2trash, tmp_path):
    test_file = tmp_path / "trash_test.txt"
    test_file.write_text("data")
    
    # Trash mode should call send2trash
    result = process_file(str(test_file), mode="trash", dry_run=False)
    assert result is True
    mock_send2trash.assert_called_once_with(str(test_file))

@patch("search_tool.time.perf_counter", side_effect=[1.0, 3.5])
@patch("search_tool.process_file", side_effect=[True, False])
def test_process_files_reports_progress_and_elapsed_time(
    mock_process_file, mock_perf_counter, capsys
):
    success_count, elapsed_seconds = process_files(["first.txt", "second.txt"], "trash")

    output = capsys.readouterr().out
    assert success_count == 1
    assert elapsed_seconds == 2.5
    assert "0/2 (0%)" in output
    assert "1/2 (50%)" in output
    assert "2/2 (100%)" in output
    assert mock_process_file.call_count == 2
    assert mock_perf_counter.call_count == 2


@patch("search_tool.send2trash")
@patch("search_tool.questionary.confirm")
@patch("search_tool.questionary.select")
@patch("search_tool.questionary.checkbox")
@patch("search_tool.questionary.path")
@patch("search_tool.questionary.text")
def test_main_trash_execution(
    mock_text,
    mock_path,
    mock_checkbox,
    mock_select,
    mock_confirm,
    mock_send2trash,
    tmp_path,
    capsys,
):
    # Setup a test file
    target_file = tmp_path / "steam_test.txt"
    target_file.write_text("dummy data")
    target_path_str = str(target_file)
    
    # Mock the sequential inputs
    mock_text.return_value.unsafe_ask.side_effect = ["steam", None]                 # User inputs search term
    mock_path.return_value.unsafe_ask.return_value = str(tmp_path)           # User inputs directory
    mock_checkbox.return_value.unsafe_ask.return_value = [target_path_str]   # User selects the file from the checkbox
    mock_select.return_value.unsafe_ask.return_value = "trash"               # User chooses to move to trash
    mock_confirm.return_value.unsafe_ask.return_value = True                # User accepts deletion (Y)
    
    # Execute main
    main()

    # Verify the file was moved to trash (it no longer exists in the original location)
    mock_send2trash.assert_called_once_with(str(target_file))
    output = capsys.readouterr().out
    assert "1/1 (100%)" in output
    assert "Tiempo transcurrido:" in output

@patch("search_tool.questionary.text")
def test_main_empty_search(mock_text):
    mock_text.return_value.unsafe_ask.return_value = ""  # User inputs empty search term
    main()