import re
from .base_parser import BaseParser

class UserParser(BaseParser):
    def __init__(self):
        super().__init__()

    def handle_command(self, cmd):
        """Handle user-related commands"""
        handlers = [
            self._handle_make_user,
            self._handle_login,
            self._handle_logout,
            self._handle_give_permissions,
            self._handle_revoke_access,
            self._handle_list_users,
            self._handle_list_permissions,
            self._handle_delete_user
        ]
        
        for handler in handlers:
            result = handler(cmd)
            if result is not None:
                return result
        
        return None

    def _handle_make_user(self, cmd):
        """Handle MAKE USER command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'make user\s+(\w+)\s+(\S+)\s+(\S+@\S+\.\S+)', cmd, re.I)
            if m:
                username = m.group(1)
                password = m.group(2)
                email = m.group(3)
                success, message = self._call_engine_function('make_user', username, password, email)
                print(message)
                return success
            return None
        except Exception as e:
            print(f"Error: User creation failed - {e}")
            return False

    def _handle_login(self, cmd):
        """Handle LOGIN command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'login\s+(\w+)\s+(\S+)', cmd, re.I)
            if m:
                username = m.group(1)
                password = m.group(2)
                success, message = self._call_engine_function('login_user', username, password)
                print(message)
                return success
            return None
        except Exception as e:
            print(f"Error: Login failed - {e}")
            return False

    def _handle_logout(self, cmd):
        """Handle LOGOUT command"""
        try:
            if cmd.lower().strip() == "logout":
                success, message = self._call_engine_function('logout_user')
                print(message)
                return success
            return None
        except Exception as e:
            print(f"Error: Logout failed - {e}")
            return False

    def _handle_give_permissions(self, cmd):
        """Handle GIVE PERMISSIONS command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'give permissions\s+(.+?)\s+to\s+(\w+)\s+for database\s+(\w+)', cmd, re.I)
            if m:
                perms_str = m.group(1)
                target_user = m.group(2)
                db_name = m.group(3)
                permissions = [p.strip() for p in perms_str.split(",")]
                success, message = self._call_engine_function('give_permissions', db_name, target_user, permissions)
                print(message)
                return success
            return None
        except Exception as e:
            print(f"Error: Failed to grant permissions - {e}")
            return False

    def _handle_revoke_access(self, cmd):
        """Handle REVOKE ACCESS command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'revoke access on\s+(\w+)\s+from\s+(\w+)', cmd, re.I)
            if m:
                db_name = m.group(1)
                target_user = m.group(2)
                success, message = self._call_engine_function('revoke_access', db_name, target_user)
                print(message)
                return success
            return None
        except Exception as e:
            print(f"Error: Failed to revoke access - {e}")
            return False

    def _handle_list_users(self, cmd):
        """Handle LIST USERS command"""
        try:
            if self.normalize_spaces(cmd).lower() == "list users":
                self._call_engine_function('list_all_users')
                return True
            return None
        except Exception as e:
            print(f"Error: Failed to list users - {e}")
            return False

    def _handle_list_permissions(self, cmd):
        """Handle LIST PERMISSIONS command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'list permissions\s+(\w+)', cmd, re.I)
            if m:
                db_name = m.group(1)
                self._call_engine_function('list_database_permissions', db_name)
                return True
            return None
        except Exception as e:
            print(f"Error: Failed to list permissions - {e}")
            return False

    def _handle_delete_user(self, cmd):
        """Handle DELETE USER command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'delete user\s+(\w+)\s+(\S+)\s+(\S+@\S+\.\S+)', cmd, re.I)
            if m:
                username = m.group(1)
                password = m.group(2)
                email = m.group(3)
                success, message = self._call_engine_function('delete_user_account', username, password, email)
                print(message)
                return success
            return None
        except Exception as e:
            print(f"Error: Failed to delete user - {e}")
            return False