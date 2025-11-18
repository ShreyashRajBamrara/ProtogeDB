from parser.command_parser import CommandParser

def main():
    parser = CommandParser()
    
    print("Welcome to ProtegoDB CLI!")
    print("Type 'help' for available commands, 'exit' to quit.")
    
    while True:
        try:
            cmd = input("ProtegoDB> ")
            parser.handle_command(cmd)
            
        except KeyboardInterrupt:
            print("\n\n Operation interrupted by user. Type 'exit' to quit or continue with commands. (control + c) by user")
            
        except EOFError:
            print("\n\n Exiting ProtegoDB CLI. Goodbye!")
            break
            
        except Exception as e:
            print(f" Unexpected error: {e}")
            print("The program will continue running. Please report this issue if it persists.")

if __name__ == "__main__":
    main()