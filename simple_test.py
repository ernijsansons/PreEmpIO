#!/usr/bin/env python3
"""
Simple test script for Domain Radar without complex dependencies
"""

import os
import sys
import subprocess
from pathlib import Path

def test_python_environment():
    """Test basic Python environment"""
    print("🐍 Testing Python Environment...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        return False
    else:
        print(f"✅ Python {sys.version}")
    
    # Test basic imports
    try:
        import json
        import asyncio
        import pathlib
        print("✅ Basic Python modules available")
    except ImportError as e:
        print(f"❌ Missing basic module: {e}")
        return False
    
    return True

def test_project_structure():
    """Test project structure"""
    print("\n📁 Testing Project Structure...")
    
    required_dirs = [
        "src",
        "src/trends",
        "src/generation", 
        "src/availability",
        "src/scoring",
        "preempio",
        "preempio/workers",
        "preempio/src"
    ]
    
    for dir_path in required_dirs:
        if os.path.exists(dir_path):
            print(f"✅ {dir_path}")
        else:
            print(f"❌ Missing: {dir_path}")
            return False
    
    return True

def test_preempio_build():
    """Test if Preempio frontend builds"""
    print("\n🌐 Testing Preempio Frontend...")
    
    preempio_dir = Path("preempio")
    if not preempio_dir.exists():
        print("❌ Preempio directory not found")
        return False
    
    # Check if package.json exists
    package_json = preempio_dir / "package.json"
    if not package_json.exists():
        print("❌ package.json not found")
        return False
    
    print("✅ package.json found")
    
    # Check if out directory exists (static build)
    out_dir = preempio_dir / "out"
    if out_dir.exists():
        print("✅ Static build output found")
        
        # Check key files
        key_files = ["index.html", "pricing.html", "_next"]
        for file_name in key_files:
            if (out_dir / file_name).exists():
                print(f"✅ {file_name}")
            else:
                print(f"❌ Missing: {file_name}")
                return False
    else:
        print("⚠️  No static build found - run 'npm run build' in preempio/")
        return False
    
    return True

def test_workers_structure():
    """Test workers structure"""
    print("\n⚡ Testing Workers Structure...")
    
    workers_dir = Path("preempio/workers")
    if not workers_dir.exists():
        print("❌ Workers directory not found")
        return False
    
    key_files = [
        "src/index.ts",
        "src/routes/ai.ts", 
        "src/routes/domains/bulk-check.ts",
        "wrangler.toml",
        "package.json"
    ]
    
    for file_path in key_files:
        full_path = workers_dir / file_path
        if full_path.exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ Missing: {file_path}")
            return False
    
    return True

def test_configuration():
    """Test configuration files"""
    print("\n⚙️  Testing Configuration...")
    
    config_files = [
        "src/config.py",
        "preempio/next.config.js",
        "preempio/tailwind.config.js",
        "preempio/workers/wrangler.toml"
    ]
    
    for file_path in config_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ Missing: {file_path}")
            return False
    
    return True

def main():
    """Main test function"""
    print("🚀 Domain Radar System Test")
    print("=" * 50)
    
    tests = [
        test_python_environment,
        test_project_structure,
        test_preempio_build,
        test_workers_structure,
        test_configuration
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test failed with error: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} passed")
    
    if passed == total:
        print("🎉 All tests passed! System ready for deployment.")
        print("\n📋 Next Steps:")
        print("1. Get Cloudflare API keys from user")
        print("2. Set up D1 database and KV namespace")
        print("3. Deploy Workers API")
        print("4. Deploy frontend to Pages")
        print("5. Configure API keys in admin portal")
        return True
    else:
        print("⚠️  Some tests failed. Please fix issues before deployment.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)