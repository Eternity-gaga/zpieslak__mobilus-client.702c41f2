import argparse
import json
import logging
import sys

from mobilus_client.app import App
from mobilus_client.config import Config

logger = logging.getLogger(__name__)


def main() -> None:
    """Main entry point for the command line interface."""
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    parser = argparse.ArgumentParser(description='Process mobilus commands')
    parser.add_argument('command', type=str, help='Command string in format "command:param1=value1,param2=value2"')
    args = parser.parse_args()
    
    try:
        config = Config()
        app = App(config)
        
        command, params = _parse_command(args.command)
        logger.info(f"Processing command: {command} with params: {params}")
        
        # Here you would typically call some app method with the parsed command
        # For example: app.process_command(command, params)
        
    except Exception as e:
        logger.error(f"Error processing command: {e}")
        sys.exit(1)


def _parse_command(command_str: str) -> tuple[str, dict[str, str]]:
    """" Parse a command string into a command and a dictionary of parameters. "
    " Example: 'command:param1=value1,param2=value2' "
    " Returns: ('command', {'param1': 'value1', 'param2': 'value2'}) "
    """
    command, *params = command_str.split(":", 1)
    params_dict = dict(param.split("=") for param in params[0].split(",")) if params else {}
    return command, params_dict


if __name__ == "__main__":
    main()
