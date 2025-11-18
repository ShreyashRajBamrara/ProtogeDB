import re
import os
import sys
from engine.database_manager import (
    create_database, use_database, list_databases, drop_database, 
    commit_transaction, rollback_transaction,
    make_user, login_user, logout_user, give_permissions, 
    revoke_access, list_all_users, list_database_permissions, delete_user_account
)
from engine.group_manager import create_group, list_groups
from engine.table_manager import create_table, list_tables, describe_table, remove_table, insert_row
from engine.operations import select_rows, update_rows, delete_rows
from engine.index_manager import create_index, list_indexes
from engine.display import print_table

class CommandParser:
    def __init__(self):
        pass

    def normalize_spaces(self, text):
        """Normalize multiple spaces to single spaces and trim"""
        return re.sub(r'\s+', ' ', text.strip())

    def parse_values(self, val_str):
        """Parse values for INSERT command with error handling"""
        try:
            val_str = self.normalize_spaces(val_str)
            if val_str.startswith("(") and val_str.endswith(")"):
                val_str = val_str[1:-1]
            parts = [v.strip().strip('"') for v in val_str.split(",")]
            return parts
        except Exception as e:
            raise ValueError(f"Error parsing values: {e}")

    def normalize_cmd(self, cmd):
        """Normalize command by removing extra spaces and semicolons"""
        cmd = self.normalize_spaces(cmd)
        return cmd.rstrip(';')

    def parse_condition(self, condition_str):
        """Parse WHERE condition string into a lambda function"""
        if not condition_str:
            return None
            
        try:
            condition_str = self.normalize_spaces(condition_str)
            m = re.match(r'(\w+)\s*([=<>]=?|>=|<=)\s*(.+)', condition_str)
            if m:
                col = m.group(1).strip()
                op = m.group(2)
                val = m.group(3).strip()
                
                # Remove quotes if present
                if val.startswith('"') and val.endswith('"'):
                    val = val[1:-1]
                elif val.startswith("'") and val.endswith("'"):
                    val = val[1:-1]
                
                # Try to convert to int or float
                try: 
                    val = int(val)
                except:
                    try: 
                        val = float(val)
                    except: 
                        pass  # Keep as string
                
                if op == "=": 
                    return lambda r: r[col] == val
                elif op == ">": 
                    return lambda r: r[col] > val
                elif op == "<": 
                    return lambda r: r[col] < val
                elif op == ">=": 
                    return lambda r: r[col] >= val
                elif op == "<=": 
                    return lambda r: r[col] <= val
                else:
                    raise ValueError(f"Unsupported operator: {op}")
            
            return None
        except Exception as e:
            raise ValueError(f"Error parsing condition '{condition_str}': {e}")

    def parse_table_attributes(self, raw_attrs):
        """Parse table attributes from CREATE TABLE command"""
        try:
            raw_attrs = self.normalize_spaces(raw_attrs)
            attrs = []
            # Split by commas but ignore commas inside parentheses
            attr_parts = re.split(r',\s*(?![^()]*\))', raw_attrs)
            for pair in attr_parts:
                parts = pair.strip().split(maxsplit=2)
                if len(parts) < 2:
                    print(f"Invalid attribute: {pair}")
                    continue
                name = parts[0]
                dtype = parts[1]
                constraint = parts[2] if len(parts) == 3 else None
                attrs.append((name, dtype, constraint))
            return attrs
        except Exception as e:
            raise ValueError(f"Error parsing table attributes: {e}")

    def handle_command(self, cmd):
        """Main command handler with comprehensive exception handling""" 
        try:
            if not cmd.strip():
                return

            cmd_norm = self.normalize_cmd(cmd)

            # Exit CLI
            if cmd_norm.lower() in ("exit", "quit"):
                print("Exiting ProtegoDB...")
                sys.exit(0)

            # Clear screen
            if cmd_norm.lower() == "clear":
                os.system('cls' if os.name == 'nt' else 'clear')
                return

            # Help
            if cmd_norm.lower() == "help":
                self.show_help()
                return

            # Try to match each command pattern
            handlers = [
                self._handle_make_user,
                self._handle_login,
                self._handle_logout,
                self._handle_give_permissions,
                self._handle_revoke_access,
                self._handle_list_users,
                self._handle_list_permissions,
                self._handle_delete_user,
                self._handle_commit,
                self._handle_rollback,
                self._handle_create_database,
                self._handle_use_database,
                self._handle_list_databases,
                self._handle_drop_database,
                self._handle_create_group,
                self._handle_list_groups,
                self._handle_create_table,
                self._handle_drop_table,
                self._handle_list_tables,
                self._handle_describe_table,
                self._handle_create_index,
                self._handle_list_indexes,
                self._handle_insert,
                self._handle_select,
                self._handle_update,
                self._handle_delete
            ]

            for handler in handlers:
                result = handler(cmd_norm)
                if result is True:
                    return  # Command was handled successfully
                elif result is False:
                    # Command was recognized but failed - error already shown by the function
                    return  
                # If result is None, continue to next handler

            print("Error: Invalid command or syntax. Type 'help' for available commands.")

        except KeyboardInterrupt:
            print("\n\nOperation cancelled by user.")
        except Exception as e:
            print(f"Error: {e}")

    def show_help(self):
        """Display help information"""
        print("""
Available commands:

User Management:
- make user <username> <password> <email>
- login <username> <password>
- logout
- delete user <username> <password> <email>

Access Control:
- give permissions <read,write,delete_only> to <user> for database <db_name>
- revoke access on <database> from <user>
- list users
- list permissions <database>

Database Operations:
- create database <name> with groups <group1, group2,...>
- use database <name>
- list databases
- drop database <name>
- create group <name>
- list groups
- create table <group.table> attributes(col_name type [constraint], ...)
- remove <group.table>
- list tables <group>
- describe <group.table>
- create index on <group.table> <column>
- list indexes <group.table>
- insert into <group.table> values(...)
- insert values(...) into <group.table>
- select * from <group.table> [where col op value]
- get * from <group.table> [where col op value]
- update <group.table> set col=value where col op value
- delete from <group.table> where col op value

Transaction Control:
- commit                    -> Commit staged changes to permanent storage
- rollback                  -> Rollback staged changes

Utility:
- clear                     -> Clear the screen
- help                      -> Show this help
- exit / quit               -> Exit the CLI
        """)

    def _handle_make_user(self, cmd):
        """Handle MAKE USER command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'make user\s+(\w+)\s+(\S+)\s+(\S+@\S+\.\S+)', cmd, re.I)
            if m:
                username = m.group(1)
                password = m.group(2)
                email = m.group(3)
                success, message = make_user(username, password, email)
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
                success, message = login_user(username, password)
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
                success, message = logout_user()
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
                success, message = give_permissions(db_name, target_user, permissions)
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
                success, message = revoke_access(db_name, target_user)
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
                list_all_users()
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
                list_database_permissions(db_name)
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
                success, message = delete_user_account(username, password, email)
                print(message)
                return success
            return None
        except Exception as e:
            print(f"Error: Failed to delete user - {e}")
            return False

    def _handle_commit(self, cmd):
        """Handle COMMIT command"""
        try:
            if cmd.lower().strip() == "commit":
                result = commit_transaction()
                print(result["message"])
                return True
            return None
        except Exception as e:
            print(f"Error: Failed to commit transaction - {e}")
            return False

    def _handle_rollback(self, cmd):
        """Handle ROLLBACK command"""
        try:
            if cmd.lower().strip() == "rollback":
                result = rollback_transaction()
                print(result["message"])
                return True
            return None
        except Exception as e:
            print(f"Error: Failed to rollback transaction - {e}")
            return False

    def _handle_create_database(self, cmd):
        """Handle CREATE DATABASE command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'create database\s+(\w+)\s+with groups\s+(.+)', cmd, re.I)
            if m:
                db_name = m.group(1)
                groups = [g.strip().strip('"') for g in m.group(2).split(",")]
                success = create_database(db_name, groups)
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
                success = use_database(db_name)
                return success
            return None
        except Exception as e:
            print(f"Error: Failed to use database - {e}")
            return False

    def _handle_list_databases(self, cmd):
        """Handle LIST DATABASES command"""
        try:
            if self.normalize_spaces(cmd).lower() == "list databases":
                list_databases()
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
                success = drop_database(db_name)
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
                success = create_group(group_name)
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
                list_groups()
                return True
            return None
        except Exception as e:
            print(f"Error: Failed to list groups - {e}")
            return False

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
                
                success = create_table(table_name, attrs)
                if success:
                    print(f"✓ Table '{table_name}' created successfully.")
                return success
            return None
        except Exception as e:
            print(f"Error: Failed to create table - {e}")
            return False

    def _handle_drop_table(self, cmd):
        """Handle REMOVE TABLE command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'remove\s+(\w+\.\w+)', cmd, re.I)
            if m:
                table_name = m.group(1)
                success = remove_table(table_name)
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
                list_tables(group_name)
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
                attrs = describe_table(table_name, return_attrs=True)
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
                success = create_index(table_name, column)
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
                list_indexes(table_name)
                return True
            return None
        except Exception as e:
            print(f"Error: Failed to list indexes - {e}")
            return False

    def _handle_insert(self, cmd):
        """Handle INSERT command"""
        try:
            cmd = self.normalize_spaces(cmd)
            # Try both patterns
            m1 = re.match(r'insert into\s+(\w+\.\w+)\s+values\s*\(\s*(.+)\s*\)', cmd, re.I)
            m2 = re.match(r'insert values\s*\(\s*(.+)\s*\)\s+into\s+(\w+\.\w+)', cmd, re.I)
            
            if m1:
                table_name = m1.group(1)
                values_str = m1.group(2)
            elif m2:
                table_name = m2.group(2)
                values_str = m2.group(1)
            else:
                return None
                
            values = self.parse_values(f"({values_str})")
            row = {}
            attrs = describe_table(table_name, return_attrs=True)
            if not attrs:
                print(f"Error: Table '{table_name}' does not exist")
                return False
            
            if len(values) != len(attrs):
                print(f"Error: Expected {len(attrs)} values, but got {len(values)}")
                return False
            
            for i, (col, dtype) in enumerate(attrs):
                val = values[i]
                # Convert type
                if dtype.lower() == "int":
                    try: 
                        val = int(val)
                    except: 
                        print(f"Error: Value '{val}' cannot be converted to INT for column '{col}'")
                        return False
                elif dtype.lower() == "float":
                    try: 
                        val = float(val)
                    except: 
                        print(f"Error: Value '{val}' cannot be converted to FLOAT for column '{col}'")
                        return False
                row[col] = val
            
            success = insert_row(table_name, row)
            if success:
                print(f"✓ Row inserted successfully into '{table_name}'")
            return success

        except Exception as e:
            print(f"Error: Insert operation failed - {e}")
            return False

    def _handle_select(self, cmd):
        """Handle SELECT/GET command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'(select|get)\s+(.+?)\s+from\s+(\w+\.\w+)(?:\s+where\s+(.+))?', cmd, re.I)
            if m:
                cols_str = m.group(2).strip()
                table_name = m.group(3)
                condition = None

                # Parse WHERE condition
                if m.group(4):
                    condition = self.parse_condition(m.group(4))

                # Get table attributes
                attrs = describe_table(table_name, return_attrs=True)
                if not attrs:
                    print(f"Error: Table '{table_name}' does not exist")
                    return False

                # Select columns
                all_cols = [col[0] for col in attrs]
                if cols_str == "*":
                    selected_cols = all_cols
                else:
                    selected_cols = [c.strip() for c in cols_str.split(",")]
                    # Validate selected columns
                    invalid_cols = [col for col in selected_cols if col not in all_cols]
                    if invalid_cols:
                        print(f"Error: Invalid columns - {', '.join(invalid_cols)}")
                        return False

                # Fetch rows
                rows = select_rows(table_name, condition)
                if not rows:
                    print("No records found matching the specified criteria")
                    return True

                # Print only selected columns
                display_rows = [{col: row.get(col) for col in selected_cols} for row in rows]
                print(f"Query returned {len(rows)} record(s):")
                print_table(display_rows, selected_cols)
                return True

            return None
        except Exception as e:
            print(f"Error: Query execution failed - {e}")
            return False

    def _handle_update(self, cmd):
        """Handle UPDATE command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'update\s+(\w+\.\w+)\s+set\s+(.+?)\s+where\s+(.+)', cmd, re.I)
            if m:
                table_name = m.group(1)
                set_part = m.group(2).strip()
                where_part = m.group(3).strip()
                
                # Parse SET clause
                set_parts = [part.strip() for part in set_part.split(",")]
                update_data = {}
                
                for set_item in set_parts:
                    if "=" not in set_item:
                        print(f"Error: Invalid SET clause - {set_item}")
                        return False
                    col, val = [x.strip() for x in set_item.split("=", 1)]
                    # Remove quotes if present
                    if val.startswith('"') and val.endswith('"'):
                        val = val[1:-1]
                    elif val.startswith("'") and val.endswith("'"):
                        val = val[1:-1]
                    # Try to convert value
                    try: 
                        val = int(val)
                    except:
                        try: 
                            val = float(val)
                        except: 
                            pass  # Keep as string
                    update_data[col] = val
                
                # Parse WHERE clause
                condition = self.parse_condition(where_part)
                if not condition:
                    print("Error: Invalid WHERE condition")
                    return False
                
                success = update_rows(table_name, update_data, condition)
                if success:
                    print(f"✓ Rows updated successfully in '{table_name}'")
                return success
            return None
        except Exception as e:
            print(f"Error: Update operation failed - {e}")
            return False

    def _handle_delete(self, cmd):
        """Handle DELETE command"""
        try:
            cmd = self.normalize_spaces(cmd)
            m = re.match(r'delete from\s+(\w+\.\w+)\s+where\s+(.+)', cmd, re.I)
            if m:
                table_name = m.group(1)
                where_part = m.group(2).strip()
                condition = self.parse_condition(where_part)
                if not condition:
                    print("Error: Invalid WHERE condition")
                    return False
                
                success = delete_rows(table_name, condition)
                if success:
                    print(f"✓ Rows deleted successfully from '{table_name}'")
                return success
            return None
        except Exception as e:
            print(f"Error: Delete operation failed - {e}")
            return False