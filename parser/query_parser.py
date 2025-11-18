import re
from .base_parser import BaseParser

class QueryParser(BaseParser):
    def __init__(self):
        super().__init__()

    def handle_command(self, cmd):
        """Handle query-related commands"""
        handlers = [
            self._handle_insert,
            self._handle_select,
            self._handle_update,
            self._handle_delete
        ]
        
        for handler in handlers:
            result = handler(cmd)
            if result is not None:
                return result
        
        return None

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
            attrs = self._call_engine_function('describe_table', table_name, return_attrs=True)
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
            
            success = self._call_engine_function('insert_row', table_name, row)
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
                attrs = self._call_engine_function('describe_table', table_name, return_attrs=True)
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
                rows = self._call_engine_function('select_rows', table_name, condition)
                if not rows:
                    print("No records found matching the specified criteria")
                    return True

                # Print only selected columns
                display_rows = [{col: row.get(col) for col in selected_cols} for row in rows]
                print(f"Query returned {len(rows)} record(s):")
                self._call_engine_function('print_table', display_rows, selected_cols)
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
                
                success = self._call_engine_function('update_rows', table_name, update_data, condition)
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
                
                success = self._call_engine_function('delete_rows', table_name, condition)
                if success:
                    print(f"✓ Rows deleted successfully from '{table_name}'")
                return success
            return None
        except Exception as e:
            print(f"Error: Delete operation failed - {e}")
            return False