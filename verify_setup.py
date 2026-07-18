#!/usr/bin/env python3
"""
MediFlow Setup Verification Script

Run this script to verify that MediFlow is properly installed and configured.
Usage: python verify_setup.py
"""

import sys
import os
from pathlib import Path


def print_header(text):
    """Print formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)


def print_success(text):
    """Print success message"""
    print(f"✅ {text}")


def print_error(text):
    """Print error message"""
    print(f"❌ {text}")


def print_info(text):
    """Print info message"""
    print(f"ℹ️  {text}")


def check_python_version():
    """Check Python version"""
    print_header("Python Version")
    
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print_success(f"Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print_error(f"Python 3.8+ required (found {version.major}.{version.minor})")
        return False


def check_package_files():
    """Check that all required files exist"""
    print_header("Package Files")
    
    required_files = [
        "mediflow/__init__.py",
        "mediflow/config.py",
        "mediflow/models.py",
        "mediflow/parser.py",
        "mediflow/detector.py",
        "requirements.txt",
        ".env.example",
    ]
    
    all_exist = True
    for file_path in required_files:
        if Path(file_path).exists():
            print_success(f"{file_path}")
        else:
            print_error(f"{file_path} (MISSING)")
            all_exist = False
    
    return all_exist


def check_dependencies():
    """Check required Python packages"""
    print_header("Dependencies")
    
    required_packages = {
        "anthropic": "0.25.0",
        "dotenv": "1.0.0",
    }
    
    all_installed = True
    for package, min_version in required_packages.items():
        try:
            mod = __import__(package if package != "dotenv" else "dotenv")
            if hasattr(mod, "__version__"):
                print_success(f"{package} (installed)")
            else:
                print_success(f"{package} (installed, version unknown)")
        except ImportError:
            print_error(f"{package} (NOT INSTALLED)")
            print_info(f"  Install with: pip install {package}>={min_version}")
            all_installed = False
    
    return all_installed


def check_environment():
    """Check environment configuration"""
    print_header("Environment Configuration")
    
    env_file = Path(".env")
    if env_file.exists():
        print_success(".env file exists")
        
        # Check for API key
        with open(env_file, "r") as f:
            content = f.read()
        
        if "ANTHROPIC_API_KEY" in content:
            if "sk-ant-" in content or "=" in content:
                # Mask the actual key
                has_value = "=" in content and len(content.split("=")[1].strip()) > 0
                if has_value:
                    print_success("ANTHROPIC_API_KEY is set")
                    return True
                else:
                    print_error("ANTHROPIC_API_KEY is empty")
                    return False
            else:
                print_error("ANTHROPIC_API_KEY value is invalid")
                return False
        else:
            print_error("ANTHROPIC_API_KEY not found in .env")
            return False
    else:
        print_error(".env file not found")
        print_info("Create it with: cp .env.example .env")
        return False


def check_imports():
    """Check that modules can be imported"""
    print_header("Module Imports")
    
    try:
        from mediflow import Config
        print_success("mediflow.Config")
    except ImportError as e:
        print_error(f"mediflow.Config: {str(e)}")
        return False
    
    try:
        from mediflow import Medicine
        print_success("mediflow.Medicine")
    except ImportError as e:
        print_error(f"mediflow.Medicine: {str(e)}")
        return False
    
    try:
        from mediflow import Patient
        print_success("mediflow.Patient")
    except ImportError as e:
        print_error(f"mediflow.Patient: {str(e)}")
        return False
    
    try:
        from mediflow import DocumentParser
        print_success("mediflow.DocumentParser")
    except ImportError as e:
        print_error(f"mediflow.DocumentParser: {str(e)}")
        return False
    
    try:
        from mediflow import ConflictDetector
        print_success("mediflow.ConflictDetector")
    except ImportError as e:
        print_error(f"mediflow.ConflictDetector: {str(e)}")
        return False
    
    return True


def check_api_key():
    """Check API key configuration"""
    print_header("API Key Validation")
    
    try:
        from mediflow import Config
        
        if not Config.ANTHROPIC_API_KEY:
            print_error("ANTHROPIC_API_KEY not set in environment")
            return False
        
        if Config.ANTHROPIC_API_KEY.startswith("sk-ant-"):
            print_success("API key format looks valid")
            return True
        else:
            print_error("API key doesn't start with 'sk-ant-'")
            return False
    
    except Exception as e:
        print_error(f"Error checking API key: {str(e)}")
        return False


def test_models():
    """Test basic model functionality"""
    print_header("Model Tests")
    
    try:
        from mediflow import Medicine, Patient
        
        # Test Medicine creation
        med = Medicine(
            name="TestMed",
            dosage="10mg",
            frequency="Daily",
            doctor="Dr. Test",
            date="2024-01-15"
        )
        print_success("Medicine model creation")
        
        # Test Patient creation
        patient = Patient(patient_id="P001", name="Test Patient")
        print_success("Patient model creation")
        
        # Test adding medicine
        patient.add_medicine(med)
        if len(patient.medications) == 1:
            print_success("Medicine management")
        else:
            print_error("Medicine management failed")
            return False
        
        # Test serialization
        json_str = patient.to_json()
        if json_str and "TestMed" in json_str:
            print_success("JSON serialization")
        else:
            print_error("JSON serialization failed")
            return False
        
        return True
    
    except Exception as e:
        print_error(f"Model test failed: {str(e)}")
        return False


def test_detector():
    """Test conflict detector"""
    print_header("Conflict Detector Test")
    
    try:
        from mediflow import ConflictDetector, Medicine
        
        detector = ConflictDetector()
        print_success("ConflictDetector initialization")
        
        # Test with medicines that have known interaction
        meds = [
            Medicine("Warfarin", "5mg", "Daily", "Dr. A", "2024-01-15"),
            Medicine("Ibuprofen", "400mg", "Twice daily", "Dr. B", "2024-01-16"),
        ]
        
        conflicts = detector.detect_conflicts(meds)
        print_success("Conflict detection execution")
        
        if conflicts.has_conflicts:
            print_success(f"Detected interaction (risk: {conflicts.risk_score:.1%})")
            return True
        else:
            print_error("Failed to detect known interaction")
            return False
    
    except Exception as e:
        print_error(f"Detector test failed: {str(e)}")
        return False


def main():
    """Run all checks"""
    print("\n" + "🏥 " + "="*56)
    print("  MediFlow Setup Verification")
    print("="*60)
    
    checks = [
        ("Python Version", check_python_version),
        ("Package Files", check_package_files),
        ("Dependencies", check_dependencies),
        ("Environment", check_environment),
        ("Module Imports", check_imports),
        ("API Key", check_api_key),
        ("Model Tests", test_models),
        ("Detector Tests", test_detector),
    ]
    
    results = []
    for check_name, check_func in checks:
        try:
            result = check_func()
            results.append((check_name, result))
        except Exception as e:
            print_error(f"{check_name}: {str(e)}")
            results.append((check_name, False))
    
    # Summary
    print_header("Summary")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for check_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status:10} {check_name}")
    
    print(f"\nResults: {passed}/{total} checks passed")
    
    if passed == total:
        print_success("All checks passed! MediFlow is ready to use.")
        print_info("Next: python examples.py")
        return 0
    else:
        print_error(f"{total - passed} check(s) failed. See above for details.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
