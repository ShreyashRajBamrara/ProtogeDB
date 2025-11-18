import re
from .base_parser import BaseParser

class DatabaseParser(BaseParser):
    def __init__(self):
        super().__init__()

    def handle_command(self, cmd):
        """Handle database-related commands"""
        handlers = [
            self._handle_create_database,
            self._handle_use_database,
            self._handle_list_databases,
            self._handle_drop_database,
            self._handle_create_group,
            self._handle_list_groups
        ]
        
        for handler in handlers:
            result = handler(cmd)
            if result is not None:
                return result
        
        return None

    def _handle_create_database(self, cmd):
        """Handle CREATE DATABASE command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'create database\s+(\w+)\s+with groups\s+(.+)', cmd, re.I)
            if m:
                db_name = m.group(1)
                groups = [g.strip().strip('"') for g in m.group(2).split(",")]
                success = self._call_engine_function('create_database', db_name, groups)
                if success:
                    print(f"✓ Database '{db_name}' created successfully with groups: {', '.join(groups)}")
                return success
            return None
        except Exception as e:
            print(f"Error: Failed to create database - {e}")
            return False

    def _handle_use_database(self, cmd):
        """Handle USE DATABASE command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'use database\s+(\w+)', cmd, re.I)
            if m:
                db_name = m.group(1)
                success = self._call_engine_function('use_database', db_name)
                return success
            return None
        except Exception as e:
            print(f"Error: Failed to use database - {e}")
            return False

    def _handle_list_databases(self, cmd):
        """Handle LIST DATABASES command"""
        try:
            if self.normalize_spaces(cmd).lower() == "list databases":
                self._call_engine_function('list_databases')
                return True
            return None
        except Exception as e:
            print(f"Error: Failed to list databases - {e}")
            return False

    def _handle_drop_database(self, cmd):
        """Handle DROP DATABASE command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'drop database\s+(\w+)', cmd, re.I)
            if m:
                db_name = m.group(1)
                success = self._call_engine_function('drop_database', db_name)
                if success:
                    print(f"✓ Database '{db_name}' dropped successfully.")
                return success
            return None
        except Exception as e:
            print(f"Error: Failed to drop database - {e}")
            return False

    def _handle_create_group(self, cmd):
        """Handle CREATE GROUP command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'create group\s+(\w+)', cmd, re.I)
            if m:
                group_name = m.group(1)
                success = self._call_engine_function('create_group', group_name)
                if success:
                    print(f"✓ Group '{group_name}' created successfully.")
                return success
            return None
        except Exception as e:
            print(f"Error: Failed to create group - {e}")
            return False

    def _handle_list_groups(self, cmd):
        """Handle LIST GROUPS command"""
        try:
            if self.normalize_spaces(cmd).lower() == "list groups":
                self._call_engine_function('list_groups')
                return True
            return None
        except Exception as e:
            print(f"Error: Failed to list groups - {e}")
            return False