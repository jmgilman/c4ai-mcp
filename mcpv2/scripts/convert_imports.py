#!/usr/bin/env python3
"""
Script to convert relative imports to absolute imports in the mcpv2 package.

This script helps migrate from relative imports (e.g., from ..config import Config)
to absolute imports (e.g., from src.config import Config) for better maintainability.
"""

import ast
import os
import re
from pathlib import Path
from typing import List, Dict, Set, Tuple


class ImportConverter:
    """Converts relative imports to absolute imports."""

    def __init__(self, src_dir: str = "src"):
        self.src_dir = Path(src_dir)
        self.package_name = "src"
        self.import_mapping: Dict[str, str] = {}
        self.processed_files: Set[str] = set()

    def scan_package_structure(self) -> None:
        """Scan the package structure to build import mappings."""
        print(f"Scanning package structure in {self.src_dir}...")

        for py_file in self.src_dir.rglob("*.py"):
            if py_file.name == "__init__.py":
                continue

            # Convert file path to module path
            relative_path = py_file.relative_to(self.src_dir)
            module_path = str(relative_path).replace(os.sep, ".").replace(".py", "")
            full_module_path = f"{self.package_name}.{module_path}"

            # Store mapping from relative path to full module path
            self.import_mapping[module_path] = full_module_path

        print(f"Found {len(self.import_mapping)} modules")

    def convert_file(self, file_path: Path) -> bool:
        """Convert relative imports to absolute imports in a single file."""
        if file_path in self.processed_files:
            return False

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Parse the file
            tree = ast.parse(content)

            # Find all import statements
            imports_to_change = []

            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom):
                    if node.module and node.module.startswith("."):
                        # This is a relative import
                        relative_module = node.module
                        level = node.level

                        # Calculate the absolute module path
                        current_file = file_path.relative_to(self.src_dir)
                        current_module = (
                            str(current_file).replace(os.sep, ".").replace(".py", "")
                        )

                        # Build the absolute path
                        if level == 1:
                            # from .module import ...
                            parent_module = ".".join(current_module.split(".")[:-1])
                            absolute_module = f"{self.package_name}.{parent_module}.{relative_module[1:]}"
                        elif level == 2:
                            # from ..module import ...
                            parent_module = ".".join(current_module.split(".")[:-2])
                            absolute_module = f"{self.package_name}.{parent_module}.{relative_module[2:]}"
                        else:
                            # Handle deeper levels if needed
                            parent_module = ".".join(
                                current_module.split(".")[: -(level - 1)]
                            )
                            absolute_module = f"{self.package_name}.{parent_module}.{relative_module[level:]}"

                        imports_to_change.append(
                            {
                                "node": node,
                                "old_module": relative_module,
                                "new_module": absolute_module,
                            }
                        )

            # Apply changes
            if imports_to_change:
                print(f"Converting {len(imports_to_change)} imports in {file_path}")

                for change in imports_to_change:
                    # Replace the relative import with absolute import
                    old_import = f"from {change['old_module']} import"
                    new_import = f"from {change['new_module']} import"

                    # Handle the case where the import is on multiple lines
                    content = re.sub(
                        rf"from\s+{re.escape(change['old_module'])}\s+import",
                        f"from {change['new_module']} import",
                        content,
                    )

                # Write the updated content
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(content)

                self.processed_files.add(file_path)
                return True

        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            return False

        return False

    def convert_all_files(self) -> int:
        """Convert all Python files in the package."""
        converted_count = 0

        for py_file in self.src_dir.rglob("*.py"):
            if self.convert_file(py_file):
                converted_count += 1

        return converted_count

    def generate_import_map(self) -> None:
        """Generate a mapping of all modules for reference."""
        print("\nModule Import Map:")
        print("=" * 50)

        for relative_path, absolute_path in sorted(self.import_mapping.items()):
            print(f"{relative_path} -> {absolute_path}")

    def validate_imports(self) -> List[str]:
        """Validate that all imports are now absolute."""
        errors = []

        for py_file in self.src_dir.rglob("*.py"):
            try:
                with open(py_file, "r", encoding="utf-8") as f:
                    content = f.read()

                # Check for relative imports
                relative_import_pattern = r"from\s+\.+[a-zA-Z_][a-zA-Z0-9_.]*\s+import"
                matches = re.findall(relative_import_pattern, content)

                if matches:
                    errors.append(f"{py_file}: Found relative imports: {matches}")

            except Exception as e:
                errors.append(f"{py_file}: Error reading file: {e}")

        return errors


def main():
    """Main function to run the import conversion."""
    converter = ImportConverter()

    print("Crawl4AI MCP Import Converter")
    print("=" * 40)

    # Scan package structure
    converter.scan_package_structure()

    # Convert all files
    print("\nConverting relative imports to absolute imports...")
    converted_count = converter.convert_all_files()

    print(f"\nConverted {converted_count} files")

    # Generate import map
    converter.generate_import_map()

    # Validate results
    print("\nValidating imports...")
    errors = converter.validate_imports()

    if errors:
        print("\nValidation errors found:")
        for error in errors:
            print(f"  - {error}")
    else:
        print("All imports validated successfully!")

    print("\nConversion complete!")


if __name__ == "__main__":
    main()
