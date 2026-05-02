#!/usr/bin/env python3
"""
Quick setup and run script for Student Performance Predictor
This script handles basic setup and runs the Flask application.
"""

import os
import sys
import subprocess
import platform

def check_python_version():
    """Check if Python version is 3.10 or higher."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print(f"❌ Python 3.10+ required. Current version: {version.major}.{version.minor}")
        print("Please upgrade Python and try again.")
        return False
    print(f"✅ Python {version.major}.{version.minor} detected")
    return True

def install_dependencies():
    """Install required dependencies."""
    print("📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        print("Please run: pip install -r requirements.txt")
        return False

def create_directories():
    """Create necessary directories if they don't exist."""
    directories = ['templates', 'static/css', 'static/js', 'tests']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    print("✅ Directory structure verified")

def run_tests():
    """Run the test suite."""
    print("🧪 Running tests...")
    try:
        result = subprocess.run([sys.executable, '-m', 'pytest', 'tests/', '-v'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ All tests passed!")
            return True
        else:
            print("⚠️  Some tests failed:")
            print(result.stdout)
            print(result.stderr)
            return False
    except FileNotFoundError:
        print("⚠️  pytest not found. Installing...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'pytest', 'pytest-flask'])
        return run_tests()

def main():
    """Main setup and run function."""
    print("🚀 Student Performance Predictor Setup")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        return
    
    # Create directories
    create_directories()
    
    # Install dependencies
    if not install_dependencies():
        return
    
    # Ask if user wants to run tests
    run_tests_choice = input("\n🧪 Run tests before starting? (y/N): ").lower().strip()
    if run_tests_choice in ['y', 'yes']:
        if not run_tests():
            print("⚠️  Tests failed, but you can still run the application")
    
    # Start the application
    print("\n🌟 Starting Student Performance Predictor...")
    print("📍 Application will be available at: http://localhost:5000")
    print("🛑 Press Ctrl+C to stop the server")
    print("=" * 50)
    
    try:
        # Import and run the Flask app
        from app import app
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n👋 Application stopped. Thank you for using Student Performance Predictor!")
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Please ensure all files are in the correct location.")
    except Exception as e:
        print(f"❌ Error starting application: {e}")

if __name__ == '__main__':
    main()
