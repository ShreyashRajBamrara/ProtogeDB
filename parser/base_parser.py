import re
import os
import sys

class BaseParser:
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
            m = re.match(r'(\w+)\=s*([<>]=?|>=|<=)\s*(.+)', condition_str)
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

    def _call_engine_function(self, func_name, *args, **kwargs):
        """Dynamically call engine functions to avoid import issues"""
        try:
            # Import engine functions directly
            if func_name in ['create_database', 'use_database', 'list_databases', 'drop_database', 
                           'commit_transaction', 'rollback_transaction', 'make_user', 'login_user', 
                           'logout_user', 'give_permissions', 'revoke_access', 'list_all_users', 
                           'list_database_permissions', 'delete_user_account']:
                from engine.database_manager import (
                    create_database, use_database, list_databases, drop_database,
                    commit_transaction, rollback_transaction, make_user, login_user,
                    logout_user, give_permissions, revoke_access, list_all_users,
                    list_database_permissions, delete_user_account
                )
                func_map = {
                    'create_database': create_database,
                    'use_database': use_database,
                    'list_databases': list_databases,
                    'drop_database': drop_database,
                    'commit_transaction': commit_transaction,
                    'rollback_transaction': rollback_transaction,
                    'make_user': make_user,
                    'login_user': login_user,
                    'logout_user': logout_user,
                    'give_permissions': give_permissions,
                    'revoke_access': revoke_access,
                    'list_all_users': list_all_users,
                    'list_database_permissions': list_database_permissions,
                    'delete_user_account': delete_user_account
                }
                return func_map[func_name](*args, **kwargs)
            
            elif func_name in ['create_group', 'list_groups']:
                from engine.group_manager import create_group, list_groups
                func_map = {
                    'create_group': create_group,
                    'list_groups': list_groups
                }
                return func_map[func_name](*args, **kwargs)
            
            elif func_name in ['create_table', 'list_tables', 'describe_table', 'remove_table', 'insert_row']:
                from engine.table_manager import create_table, list_tables, describe_table, remove_table, insert_row
                func_map = {
                    'create_table': create_table,
                    'list_tables': list_tables,
                    'describe_table': describe_table,
                    'remove_table': remove_table,
                    'insert_row': insert_row
                }
                return func_map[func_name](*args, **kwargs)
            
            elif func_name in ['select_rows', 'update_rows', 'delete_rows']:
                from engine.operations import select_rows, update_rows, delete_rows
                func_map = {
                    'select_rows': select_rows,
                    'update_rows': update_rows,
                    'delete_rows': delete_rows
                }
                return func_map[func_name](*args, **kwargs)
            
            elif func_name in ['create_index', 'list_indexes']:
                from engine.index_manager import create_index, list_indexes
                func_map = {
                    'create_index': create_index,
                    'list_indexes': list_indexes
                }
                return func_map[func_name](*args, **kwargs)
            
            elif func_name == 'print_table':
                from engine.display import print_table
                return print_table(*args, **kwargs)
            
            raise ImportError(f"Function {func_name} not found in engine modules")
            
        except ImportError as e:
            print(f"Error: Engine module import failed for '{func_name}' - {e}")
            return False
        except KeyError as e:
            print(f"Error: Engine function '{func_name}' not found - {e}")
            return False
        except Exception as e:
            print(f"Error calling {func_name}: {e}")
            return False