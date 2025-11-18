from .base_parser import BaseParser

class TransactionParser(BaseParser):
    def __init__(self):
        super().__init__()

    def handle_command(self, cmd):
        """Handle transaction-related commands"""
        handlers = [
            self._handle_commit,
            self._handle_rollback
        ]
        
        for handler in handlers:
            result = handler(cmd)
            if result is not None:
                return result
        
        return None

    def _handle_commit(self, cmd):
        """Handle COMMIT command"""
        try:
            if cmd.lower().strip() == "commit":
                result = self._call_engine_function('commit_transaction')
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
                result = self._call_engine_function('rollback_transaction')
                print(result["message"])
                return True
            return None
        except Exception as e:
            print(f"Error: Failed to rollback transaction - {e}")
            return False