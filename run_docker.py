#!/usr/bin/env python3
"""
ChatTTS API Docker Runner - Cross-platform Python Script
Supports Windows, macOS, and Linux
"""

import subprocess
import sys
import time
import os
import argparse
import urllib.request
import urllib.error
from typing import Optional


class Colors:
    """ANSI color codes for terminal output"""
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

    @staticmethod
    def disable():
        """Disable colors on Windows or when not supported"""
        Colors.BLUE = ''
        Colors.GREEN = ''
        Colors.YELLOW = ''
        Colors.RED = ''
        Colors.ENDC = ''
        Colors.BOLD = ''


# Detect if running on Windows and disable colors if needed
if sys.platform == 'win32':
    Colors.disable()


def print_info(message: str):
    """Print info message"""
    print(f"{Colors.BLUE}[INFO]{Colors.ENDC} {message}")


def print_success(message: str):
    """Print success message"""
    print(f"{Colors.GREEN}[SUCCESS]{Colors.ENDC} {message}")


def print_warning(message: str):
    """Print warning message"""
    print(f"{Colors.YELLOW}[WARNING]{Colors.ENDC} {message}")


def print_error(message: str):
    """Print error message"""
    print(f"{Colors.RED}[ERROR]{Colors.ENDC} {message}")


def run_command(cmd: list, check: bool = True) -> int:
    """Run a shell command"""
    try:
        result = subprocess.run(cmd, check=False)
        return result.returncode
    except Exception as e:
        print_error(f"Failed to run command: {e}")
        if check:
            sys.exit(1)
        return 1


def check_docker_installed() -> bool:
    """Check if Docker is installed"""
    try:
        subprocess.run(['docker', '--version'], 
                      capture_output=True, check=True, text=True)
        print_success("Docker is installed")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print_error("Docker is not installed or not in PATH")
        return False


def check_container_running(container_name: str) -> bool:
    """Check if a container is already running"""
    try:
        result = subprocess.run(
            ['docker', 'ps', '--filter', f'name={container_name}', 
             '--format', '{{.Names}}'],
            capture_output=True, text=True, check=True
        )
        return container_name in result.stdout
    except subprocess.CalledProcessError:
        return False


def get_container_id(container_name: str) -> Optional[str]:
    """Get container ID"""
    try:
        result = subprocess.run(
            ['docker', 'ps', '--filter', f'name={container_name}', 
             '--format', '{{.ID}}'],
            capture_output=True, text=True, check=True
        )
        return result.stdout.strip()[:12] if result.stdout.strip() else None
    except subprocess.CalledProcessError:
        return None


def build_image(image_name: str, tag: str) -> bool:
    """Build Docker image"""
    print_info(f"Building Docker image '{image_name}:{tag}'...")
    
    if run_command(['docker', 'build', '-t', f'{image_name}:{tag}', '.'], check=False) == 0:
        print_success("Docker image built successfully")
        return True
    else:
        print_error("Failed to build Docker image")
        return False


def cleanup_container(container_name: str):
    """Remove stopped container"""
    try:
        subprocess.run(['docker', 'rm', '-f', container_name],
                      capture_output=True, check=False)
    except Exception:
        pass


def run_container(image_name: str, tag: str, container_name: str, 
                 api_port: str) -> bool:
    """Run Docker container"""
    print_info("Starting Docker container...")
    
    cmd = [
        'docker', 'run',
        '-d',
        '--name', container_name,
        '-p', f'{api_port}:8000',
        '-e', 'PYTHONUNBUFFERED=1',
        '-e', 'PYTORCH_ENABLE_MPS_FALLBACK=1',
        '-v', 'pytorch_cache:/root/.cache/torch',
        '-v', 'huggingface_cache:/root/.cache/huggingface',
        '--restart', 'unless-stopped',
        f'{image_name}:{tag}'
    ]
    
    if run_command(cmd, check=False) == 0:
        print_success("Docker container started successfully")
        return True
    else:
        print_error("Failed to start Docker container")
        return False


def wait_for_api(api_url: str, max_attempts: int = 60) -> bool:
    """Wait for API to be ready"""
    print_info("Waiting for API to be ready...")
    
    for attempt in range(max_attempts):
        try:
            response = urllib.request.urlopen(f'{api_url}/health', timeout=2)
            if response.status == 200:
                print_success("API is ready!")
                return True
        except (urllib.error.URLError, urllib.error.HTTPError, Exception):
            pass
        
        sys.stdout.write('.')
        sys.stdout.flush()
        time.sleep(1)
    
    print()
    print_warning("API did not respond within timeout period")
    return False


def display_info(container_name: str, image_name: str, tag: str, 
                api_url: str, api_port: str):
    """Display API information"""
    
    container_id = get_container_id(container_name)
    
    print()
    print(f"{Colors.GREEN}{'='*60}{Colors.ENDC}")
    print(f"{Colors.GREEN}ChatTTS API Docker Container Information{Colors.ENDC}")
    print(f"{Colors.GREEN}{'='*60}{Colors.ENDC}")
    print()
    
    print(f"Container Name:     {Colors.BLUE}{container_name}{Colors.ENDC}")
    if container_id:
        print(f"Container ID:       {Colors.BLUE}{container_id}{Colors.ENDC}")
    print(f"Image:              {Colors.BLUE}{image_name}:{tag}{Colors.ENDC}")
    print()
    print(f"API URL:            {Colors.BLUE}{api_url}{Colors.ENDC}")
    print(f"API Port:           {Colors.BLUE}{api_port}{Colors.ENDC}")
    print()
    print(f"{Colors.YELLOW}Available Endpoints:{Colors.ENDC}")
    print(f"  GET     {Colors.BLUE}{api_url}/{Colors.ENDC}                   - Root endpoint")
    print(f"  GET     {Colors.BLUE}{api_url}/health{Colors.ENDC}            - Health check")
    print(f"  POST    {Colors.BLUE}{api_url}/tts{Colors.ENDC}               - Text-to-Speech")
    print(f"  POST    {Colors.BLUE}{api_url}/tts-batch{Colors.ENDC}         - Batch Text-to-Speech")
    print(f"  GET     {Colors.BLUE}{api_url}/docs{Colors.ENDC}              - Swagger UI")
    print(f"  GET     {Colors.BLUE}{api_url}/redoc{Colors.ENDC}             - ReDoc documentation")
    print()
    print(f"{Colors.YELLOW}Useful Commands:{Colors.ENDC}")
    print(f"  View logs:          {Colors.BLUE}docker logs -f {container_name}{Colors.ENDC}")
    print(f"  Stop container:     {Colors.BLUE}docker stop {container_name}{Colors.ENDC}")
    print(f"  Remove container:   {Colors.BLUE}docker rm {container_name}{Colors.ENDC}")
    print(f"  Remove image:       {Colors.BLUE}docker rmi {image_name}:{tag}{Colors.ENDC}")
    print(f"  Restart container:  {Colors.BLUE}docker restart {container_name}{Colors.ENDC}")
    print()
    print(f"{Colors.GREEN}{'='*60}{Colors.ENDC}")
    print()


def show_usage():
    """Show usage information"""
    parser = argparse.ArgumentParser(
        description='ChatTTS API Docker Runner',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_docker.py              # Build and run (default)
  python run_docker.py build        # Build only
  python run_docker.py stop         # Stop container
  python run_docker.py logs         # Show logs
  python run_docker.py clean        # Remove container and image
        """
    )
    parser.add_argument('command', nargs='?', default='run',
                       choices=['build', 'run', 'stop', 'restart', 'logs', 'clean', 'help'],
                       help='Command to execute')
    return parser


def main():
    """Main entry point"""
    parser = show_usage()
    args = parser.parse_args()
    
    # Configuration
    image_name = 'chattts-api'
    tag = 'latest'
    container_name = 'chattts-api-container'
    api_port = '8000'
    api_url = f'http://localhost:{api_port}'
    
    print()
    print(f"{Colors.BOLD}ChatTTS API Docker Runner{Colors.ENDC}")
    print()
    
    # Handle commands
    if args.command == 'build':
        if not check_docker_installed():
            sys.exit(1)
        if not build_image(image_name, tag):
            sys.exit(1)
    
    elif args.command == 'run':
        if not check_docker_installed():
            sys.exit(1)
        
        if check_container_running(container_name):
            print_warning(f"Container '{container_name}' is already running")
            display_info(container_name, image_name, tag, api_url, api_port)
            sys.exit(0)
        
        if not build_image(image_name, tag):
            sys.exit(1)
        
        cleanup_container(container_name)
        
        if not run_container(image_name, tag, container_name, api_port):
            sys.exit(1)
        
        time.sleep(5)
        
        if wait_for_api(api_url):
            display_info(container_name, image_name, tag, api_url, api_port)
        else:
            print_warning("API may take longer to initialize")
            display_info(container_name, image_name, tag, api_url, api_port)
    
    elif args.command == 'stop':
        if not check_docker_installed():
            sys.exit(1)
        
        if run_command(['docker', 'stop', container_name], check=False) == 0:
            print_success("Container stopped successfully")
        else:
            print_error("Container is not running")
            sys.exit(1)
    
    elif args.command == 'restart':
        if not check_docker_installed():
            sys.exit(1)
        
        if run_command(['docker', 'restart', container_name], check=False) == 0:
            print_success("Container restarted successfully")
            time.sleep(3)
            wait_for_api(api_url)
            display_info(container_name, image_name, tag, api_url, api_port)
        else:
            print_error("Container is not running")
            sys.exit(1)
    
    elif args.command == 'logs':
        if not check_docker_installed():
            sys.exit(1)
        
        print_info("Showing container logs (press Ctrl+C to exit)...")
        run_command(['docker', 'logs', '-f', container_name], check=False)
    
    elif args.command == 'clean':
        if not check_docker_installed():
            sys.exit(1)
        
        print_info("Cleaning up Docker resources...")
        subprocess.run(['docker', 'rm', '-f', container_name], 
                      capture_output=True, check=False)
        subprocess.run(['docker', 'rmi', f'{image_name}:{tag}'], 
                      capture_output=True, check=False)
        print_success("Cleanup completed")
    
    elif args.command == 'help':
        parser.print_help()


if __name__ == '__main__':
    main()
