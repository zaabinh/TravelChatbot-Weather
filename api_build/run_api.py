#!/usr/bin/env python
"""
Weather Forecasting API - Startup Script

Runs the FastAPI backend with appropriate configuration.
"""

import os
import sys
import subprocess
from pathlib import Path

def main():
    """Start the API server"""
    
    # Get the app directory
    app_dir = Path(__file__).parent / "app"
    
    print("=" * 60)
    print("Weather Forecasting API - Starting Server")
    print("=" * 60)
    
    # Change to app directory
    os.chdir(app_dir)
    print(f"Working directory: {app_dir}")
    
    # Parse arguments
    mode = sys.argv[1] if len(sys.argv) > 1 else "dev"
    
    if mode == "dev":
        # Development mode with auto-reload
        print("\nStarting in DEVELOPMENT mode (with auto-reload)...")
        cmd = [
            sys.executable, "-m", "uvicorn",
            "main:app",
            "--reload",
            "--host", "0.0.0.0",
            "--port", "8000"
        ]
    elif mode == "prod":
        # Production mode with workers
        print("\nStarting in PRODUCTION mode (4 workers)...")
        cmd = [
            sys.executable, "-m", "uvicorn",
            "main:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--workers", "4"
        ]
    elif mode == "test":
        # Test mode
        print("\nRunning tests...")
        cmd = [
            sys.executable, "-m", "pytest",
            "test_app.py", "test_services.py", "-v"
        ]
    else:
        print(f"Unknown mode: {mode}")
        print("Usage: python run_api.py [dev|prod|test]")
        sys.exit(1)
    
    print(f"\nCommand: {' '.join(cmd)}")
    print("\nAPI will be available at:")
    print("  - http://localhost:8000")
    print("  - Swagger UI: http://localhost:8000/docs")
    print("  - ReDoc: http://localhost:8000/redoc")
    print("\nPress Ctrl+C to stop the server\n")
    print("=" * 60)
    
    # Run the command
    try:
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\n\nServer stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
