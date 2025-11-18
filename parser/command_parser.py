import os
import sys
from .base_parser import BaseParser
from .user_parser import UserParser
from .database_parser import DatabaseParser
from .table_parser import TableParser
from .query_parser import QueryParser
from .transaction_parser import TransactionParser

class CommandParser:
    def __init__(self):
        self.parsers = {
            'user': UserParser(),
            'database': DatabaseParser(),
            'table': TableParser(),
            'query': QueryParser(),
            'transaction': TransactionParser()
        }
        self.base_parser = BaseParser()

    def normalize_cmd(self, cmd):
        """Delegate to base parser"""
        return self.base_parser.normalize_cmd(cmd)

    def show_help(self):
        """Delegate to base parser"""
        return self.base_parser.show_help()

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

            # Try each parser in order
            for parser_name, parser in self.parsers.items():
                result = parser.handle_command(cmd_norm)
                if result is True:
                    return  # Command was handled successfully
                elif result is False:
                    # Command was recognized but failed - error already shown by the function
                    return  
                # If result is None, continue to next parser

            print("Error: Invalid command or syntax. Type 'help' for available commands.")

        except KeyboardInterrupt:
            print("\n\nOperation cancelled by user.")
        except Exception as e:
            print(f"Error: {e}")