import re
from .base_parser import BaseParser

class TableParser(BaseParser):
    def __init__(self):
        super().__init__()

    def handle_command(self, cmd):
        """Handle table-related commands"""
        handlers = [
            self._handle_create_table,
            self._handle_drop_table,
            self._handle_remove_table,
            self._handle_list_tables,
            self._handle_describe_table,
            self._handle_create_index,
            self._handle_list_indexes
        ]
        
        for handler in handlers:
            result = handler(cmd)
            if result is not None:
                return result
        
        return None

    def _handle_create_table(self, cmd):
        """Handle CREATE TABLE command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'create table\s+(\w+\.\w+)\s+attributes\s*\(\s*(.+)\s*\)', cmd, re.I)
            if m:
                table_name = m.group(1)
                raw_attrs = m.group(2)
                attrs = self.parse_table_attributes(raw_attrs)
                if not attrs:
                    print("Error: No valid attributes provided")
                    return False
                
                success = self._call_engine_function('create_table', table_name, attrs)
                if success:
                    print(f"✓ Table '{table_name}' created successfully.")
                return success
            return None
        except Exception as e:
            print(f"Error: Failed to create table - {e}")
            return False

    def _handle_drop_table(self, cmd):
        """Handle DROP TABLE command (alias for REMOVE)"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'drop table\s+(\w+\.\w+)', cmd, re.I)
            if m:
                table_name = m.group(1)
                success = self._call_engine_function('remove_table', table_name)
                if success:
                    print(f"✓ Table '{table_name}' dropped successfully.")
                return success
            return None
        except Exception as e:
            print(f"Error: Failed to drop table - {e}")
            return False

    def _handle_remove_table(self, cmd):
        """Handle REMOVE TABLE command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'remove\s+(\w+\.\w+)', cmd, re.I)
            if m:
                table_name = m.group(1)
                success = self._call_engine_function('remove_table', table_name)
                if success:
                    print(f"✓ Table '{table_name}' removed successfully.")
                return success
            return None
        except Exception as e:
            print(f"Error: Failed to remove table - {e}")
            return False

    def _handle_list_tables(self, cmd):
        """Handle LIST TABLES command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'list tables\s+(\w+)', cmd, re.I)
            if m:
                group_name = m.group(1)
                self._call_engine_function('list_tables', group_name)
                return True
            return None
        except Exception as e:
            print(f"Error: Failed to list tables - {e}")
            return False

    def _handle_describe_table(self, cmd):
        """Handle DESCRIBE TABLE command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'describe\s+(\w+\.\w+)', cmd, re.I)
            if m:
                table_name = m.group(1)
                attrs = self._call_engine_function('describe_table', table_name, return_attrs=True)
                if not attrs:
                    print(f"Error: Table '{table_name}' does not exist")
                    return False
                print(f"Table structure for '{table_name}':")
                for col, dtype in attrs:
                    print(f"  {col}: {dtype}")
                return True
            return None
        except Exception as e:
            print(f"Error: Failed to describe table - {e}")
            return False

    def _handle_create_index(self, cmd):
        """Handle CREATE INDEX command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'create index on\s+(\w+\.\w+)\s+(\w+)', cmd, re.I)
            if m:
                table_name = m.group(1)
                column = m.group(2)
                success = self._call_engine_function('create_index', table_name, column)
                if success:
                    print(f"✓ Index created on '{table_name}.{column}' successfully.")
                return success
            return None
        except Exception as e:
            print(f"Error: Failed to create index - {e}")
            return False

    def _handle_list_indexes(self, cmd):
        """Handle LIST INDEXES command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'list indexes\s+(\w+\.\w+)', cmd, re.I)
            if m:
                table_name = m.group(1)
                self._call_engine_function('list_indexes', table_name)
                return True
            return None
        except Exception as e:
            print(f"Error: Failed to list indexes - {e}")
            return False