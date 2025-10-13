import re
import os
import sys
from engine.database_manager import create_database, use_database, list_databases, drop_database
from engine.group_manager import create_group, list_groups
from engine.table_manager import create_table, list_tables, describe_table, remove_table, insert_row
from engine.operations import select_rows, update_rows, delete_rows
from engine.index_manager import create_index, list_indexes
from engine.display import print_table

class CommandParser:
    def __init__(self):
        pass

    def parse_values(self, val_str):
        """Parse values for INSERT command with error handling"""
        try:
            val_str = val_str.strip()
            if val_str.startswith("(") and val_str.endswith(")"):
                val_str = val_str[1:-1]
            parts = [v.strip().strip('"') for v in val_str.split(",")]
            return parts
        except Exception as e:
            raise ValueError(f"Error parsing values: {e}")

    def normalize_cmd(self, cmd):
        """Normalize command by removing extra spaces and semicolons"""
        return cmd.strip().rstrip(';')

    def parse_condition(self, condition_str):
        """Parse WHERE condition string into a lambda function"""
        if not condition_str:
            return None
            
        try:
            m = re.match(r'(.*?)(=|>|<|>=|<=)(.*)', condition_str.strip())
            if m:
                col = m.group(1).strip()
                op = m.group(2)
                val = m.group(3).strip()
                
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
            attrs = []
            attr_parts = re.split(r',(?![^()]*\))', raw_attrs)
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
                print("Exiting CLI...")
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
                if handler(cmd_norm):
                    return

            print("Invalid command or syntax. Type 'help' for available commands.")

        except KeyboardInterrupt:
            print("\n\nOperation cancelled by user.")
        except Exception as e:
            print(f"Error: {e}")

    def show_help(self):
        """Display help information"""
        print("""
Available commands:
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
- clear            -> Clear the screen
- help             -> Show this help
- exit / quit      -> Exit the CLI
        """)

    def _handle_create_database(self, cmd):
        """Handle CREATE DATABASE command"""
        try:
            m = re.match(r'create database "?(\w+)"? with groups (.*)', cmd, re.I)
            if m:
                db_name = m.group(1)
                groups = [g.strip().strip('"') for g in m.group(2).split(",")]
                create_database(db_name, groups)
                use_database(db_name)
                print(f"Database '{db_name}' created successfully with groups: {', '.join(groups)}")
                return True
            return False
        except Exception as e:
            raise Exception(f"Failed to create database: {e}")

    def _handle_use_database(self, cmd):
        """Handle USE DATABASE command"""
        try:
            m = re.match(r'use database "?(\w+)"?', cmd, re.I)
            if m:
                db_name = m.group(1)
                use_database(db_name)
                print(f"Database Selected: {db_name}")
                return True
            return False
        except Exception as e:
            raise Exception(f"Failed to use database: {e}")

    def _handle_list_databases(self, cmd):
        """Handle LIST DATABASES command"""
        try:
            if cmd.lower() == "list databases":
                list_databases()
                return True
            return False
        except Exception as e:
            raise Exception(f"Failed to list databases: {e}")

    def _handle_drop_database(self, cmd):
        """Handle DROP DATABASE command"""
        try:
            m = re.match(r'drop database "?(\w+)"?', cmd, re.I)
            if m:
                db_name = m.group(1)
                drop_database(db_name)
                print(f"Database '{db_name}' dropped successfully.")
                return True
            return False
        except Exception as e:
            raise Exception(f"Failed to drop database: {e}")

    def _handle_create_group(self, cmd):
        """Handle CREATE GROUP command"""
        try:
            m = re.match(r'create group "?(\w+)"?', cmd, re.I)
            if m:
                group_name = m.group(1)
                create_group(group_name)
                print(f"Group '{group_name}' created successfully.")
                return True
            return False
        except Exception as e:
            raise Exception(f"Failed to create group: {e}")

    def _handle_list_groups(self, cmd):
        """Handle LIST GROUPS command"""
        try:
            if cmd.lower() == "list groups":
                list_groups()
                return True
            return False
        except Exception as e:
            raise Exception(f"Failed to list groups: {e}")

    def _handle_create_table(self, cmd):
        """Handle CREATE TABLE command"""
        try:
            m = re.match(r'create table (\w+\.\w+) attributes\((.*)\)', cmd, re.I)
            if m:
                table_name = m.group(1)
                raw_attrs = m.group(2)
                attrs = self.parse_table_attributes(raw_attrs)
                if not attrs:
                    raise ValueError("No valid attributes provided")
                create_table(table_name, attrs)
                print(f"Table '{table_name}' created successfully.")
                return True
            return False
        except Exception as e:
            raise Exception(f"Failed to create table: {e}")

    def _handle_drop_table(self, cmd):
        """Handle REMOVE TABLE command"""
        try:
            m = re.match(r'remove (\w+\.\w+)', cmd, re.I)
            if m:
                table_name = m.group(1)
                remove_table(table_name)
                print(f"Table '{table_name}' removed successfully.")
                return True
            return False
        except Exception as e:
            raise Exception(f"Failed to remove table: {e}")

    def _handle_list_tables(self, cmd):
        """Handle LIST TABLES command"""
        try:
            m = re.match(r'list tables (\w+)', cmd, re.I)
            if m:
                group_name = m.group(1)
                list_tables(group_name)
                return True
            return False
        except Exception as e:
            raise Exception(f"Failed to list tables: {e}")

    def _handle_describe_table(self, cmd):
        """Handle DESCRIBE TABLE command"""
        try:
            m = re.match(r'describe (\w+\.\w+)', cmd, re.I)
            if m:
                table_name = m.group(1)
                attrs = describe_table(table_name, return_attrs=True)
                if not attrs:
                    print(f"Table '{table_name}' has no columns or doesn't exist.")
                    return True
                print(f"Structure for '{table_name}':")
                for col, dtype in attrs:
                    print(f"  {col}: {dtype}")
                return True
            return False
        except Exception as e:
            raise Exception(f"Failed to describe table: {e}")

    def _handle_create_index(self, cmd):
        """Handle CREATE INDEX command"""
        try:
            m = re.match(r'create index on (\w+\.\w+) (\w+)', cmd, re.I)
            if m:
                table_name = m.group(1)
                column = m.group(2)
                create_index(table_name, column)
                print(f"Index created on '{table_name}.{column}' successfully.")
                return True
            return False
        except Exception as e:
            raise Exception(f"Failed to create index: {e}")

    def _handle_list_indexes(self, cmd):
        """Handle LIST INDEXES command"""
        try:
            m = re.match(r'list indexes (\w+\.\w+)', cmd, re.I)
            if m:
                table_name = m.group(1)
                list_indexes(table_name)
                return True
            return False
        except Exception as e:
            raise Exception(f"Failed to list indexes: {e}")

    def _handle_insert(self, cmd):
        """Handle INSERT command"""
        try:
            m = re.match(r'(?:insert into (\w+\.\w+) values\((.*)\))|(?:insert values\((.*)\) into (\w+\.\w+))', cmd, re.I)
            if m:
                table_name = m.group(1) if m.group(1) else m.group(4)
                values_str = m.group(2) if m.group(2) else m.group(3)
                values = self.parse_values(f"({values_str})")
                row = {}
                attrs = describe_table(table_name, return_attrs=True)
                if not attrs:
                    raise ValueError(f"Table '{table_name}' not found or has no schema defined.")
                
                if len(values) != len(attrs):
                    raise ValueError(f"Expected {len(attrs)} values, but got {len(values)}")
                
                for i, (col, dtype) in enumerate(attrs):
                    val = values[i]
                    # Convert type
                    if dtype.lower() == "int":
                        try: 
                            val = int(val)
                        except: 
                            raise ValueError(f"Value '{val}' cannot be converted to INT for column '{col}'")
                    elif dtype.lower() == "float":
                        try: 
                            val = float(val)
                        except: 
                            raise ValueError(f"Value '{val}' cannot be converted to FLOAT for column '{col}'")
                    row[col] = val
                
                insert_row(table_name, row)
                print(f"row insertion into '{table_name}' successfull.")
                return True
            return False
        except Exception as e:
            raise Exception(f"Failed to insert row: {e}")

    def _handle_select(self, cmd):
        """Handle SELECT/GET command"""
        try:
            m = re.match(r'(select|get) (.+) from (\w+\.\w+)(?: where (.*))?', cmd, re.I)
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
                    raise ValueError(f"Table '{table_name}' does not exist or has no columns.")

                # Select columns
                all_cols = [col[0] for col in attrs]
                if cols_str == "*":
                    selected_cols = all_cols
                else:
                    selected_cols = [c.strip() for c in cols_str.split(",")]
                    # Validate selected columns
                    invalid_cols = [col for col in selected_cols if col not in all_cols]
                    if invalid_cols:
                        raise ValueError(f"Invalid columns: {', '.join(invalid_cols)}")

                # Fetch rows
                rows = select_rows(table_name, condition)
                if not rows:
                    print("No rows found matching the criteria.")
                    return True

                # Print only selected columns
                display_rows = [{col: row.get(col) for col in selected_cols} for row in rows]
                print(f"Found {len(rows)} row(s):")
                print_table(display_rows, selected_cols)
                return True

            return False
        except Exception as e:
            raise Exception(f"Failed to execute SELECT: {e}")

    def _handle_update(self, cmd):
        """Handle UPDATE command"""
        try:
            m = re.match(r'update (\w+\.\w+) set (.*) where (.*)', cmd, re.I)
            if m:
                table_name = m.group(1)
                set_part = m.group(2).strip()
                where_part = m.group(3).strip()
                
                # Parse SET clause
                set_parts = [part.strip() for part in set_part.split(",")]
                update_data = {}
                
                for set_item in set_parts:
                    if "=" not in set_item:
                        raise ValueError(f"Invalid SET clause: {set_item}")
                    col, val = [x.strip() for x in set_item.split("=", 1)]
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
                    raise ValueError("Invalid WHERE condition")
                
                update_rows(table_name, update_data, condition)
                print(f"Rows updated in '{table_name}' successfully.")
                return True
            return False
        except Exception as e:
            raise Exception(f"Failed to update rows: {e}")

    def _handle_delete(self, cmd):
        """Handle DELETE command"""
        try:
            m = re.match(r'delete from (\w+\.\w+) where (.*)', cmd, re.I)
            if m:
                table_name = m.group(1)
                where_part = m.group(2).strip()
                condition = self.parse_condition(where_part)
                if not condition:
                    raise ValueError("Invalid WHERE condition")
                
                delete_rows(table_name, condition)
                print(f"Rows deleted from '{table_name}' successfully.")
                return True
            return False
        except Exception as e:
            raise Exception(f"Failed to delete rows: {e}")