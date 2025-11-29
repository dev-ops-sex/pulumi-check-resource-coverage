#!/usr/bin/env python3
"""
Test script to verify task extraction functionality.
"""
import sys
from snapshot_parser import extract_tasks
from export_tasks import TaskExporter


def test_json_extraction():
    """Test extraction from JSON snapshot."""
    print("=" * 70)
    print("Testing JSON Extraction")
    print("=" * 70)
    
    try:
        tasks = extract_tasks("sample_browser_snapshot.json")
        print(f"✓ Successfully extracted {len(tasks.tasks)} tasks from JSON")
        
        # Verify fields
        for i, task in enumerate(tasks.tasks, 1):
            print(f"\nTask {i}: {task.title}")
            print(f"  Priority: {task.priority.value}")
            print(f"  Status: {task.status.value}")
            print(f"  Effort: {task.effort_points} points")
            print(f"  Dependencies: {len(task.dependencies)} items")
            print(f"  Tags: {', '.join(task.tags)}")
            
            # Verify all required fields are present
            assert task.title, "Title is missing"
            assert task.priority, "Priority is missing"
            assert task.status, "Status is missing"
            
        print("\n✓ All JSON tasks validated successfully")
        return True
        
    except Exception as e:
        print(f"✗ JSON extraction failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_html_extraction():
    """Test extraction from HTML snapshot."""
    print("\n" + "=" * 70)
    print("Testing HTML Extraction")
    print("=" * 70)
    
    try:
        tasks = extract_tasks("sample_browser_snapshot.html")
        print(f"✓ Successfully extracted {len(tasks.tasks)} tasks from HTML")
        
        # Verify fields
        for i, task in enumerate(tasks.tasks, 1):
            print(f"\nTask {i}: {task.title}")
            print(f"  Priority: {task.priority.value}")
            print(f"  Status: {task.status.value}")
            print(f"  Effort: {task.effort_points} points")
            print(f"  Dependencies: {len(task.dependencies)} items")
            print(f"  Has implementation details: {bool(task.implementation_details)}")
            
            # Verify all required fields are present
            assert task.title, "Title is missing"
            assert task.priority, "Priority is missing"
            assert task.status, "Status is missing"
            
        print("\n✓ All HTML tasks validated successfully")
        return True
        
    except Exception as e:
        print(f"✗ HTML extraction failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_exports():
    """Test export functionality."""
    print("\n" + "=" * 70)
    print("Testing Export Functionality")
    print("=" * 70)
    
    try:
        tasks = extract_tasks("sample_browser_snapshot.json")
        exporter = TaskExporter()
        
        # Test JSON export
        exporter.to_json(tasks, "test_output.json")
        print("✓ JSON export successful")
        
        # Test CSV export
        exporter.to_csv(tasks, "test_output.csv")
        print("✓ CSV export successful")
        
        # Test Markdown export
        exporter.to_markdown(tasks, "test_output.md")
        print("✓ Markdown export successful")
        
        return True
        
    except Exception as e:
        print(f"✗ Export failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("\n" + "=" * 70)
    print("Task Extraction Test Suite")
    print("=" * 70 + "\n")
    
    results = []
    
    # Run tests
    results.append(("JSON Extraction", test_json_extraction()))
    results.append(("HTML Extraction", test_html_extraction()))
    results.append(("Export Functionality", test_exports()))
    
    # Summary
    print("\n" + "=" * 70)
    print("Test Summary")
    print("=" * 70)
    
    for test_name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    total_passed = sum(1 for _, passed in results if passed)
    total_tests = len(results)
    
    print(f"\nTotal: {total_passed}/{total_tests} tests passed")
    
    if total_passed == total_tests:
        print("\n🎉 All tests passed!")
        return 0
    else:
        print("\n⚠️  Some tests failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
