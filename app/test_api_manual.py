#!/usr/bin/env python3
"""
Manual test script for ChatTTS API
Can be run independently to test the API endpoints
"""

import requests
import json
import time
import sys
from typing import Optional


class APITester:
    """Test helper for ChatTTS API"""
    
    def __init__(self, api_url: str = "http://localhost:8000"):
        self.api_url = api_url
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json"
        })
    
    def print_header(self, title: str):
        """Print section header"""
        print(f"\n{'='*60}")
        print(f"  {title}")
        print(f"{'='*60}\n")
    
    def print_success(self, message: str):
        """Print success message"""
        print(f"✓ SUCCESS: {message}")
    
    def print_error(self, message: str):
        """Print error message"""
        print(f"✗ ERROR: {message}")
    
    def print_info(self, message: str):
        """Print info message"""
        print(f"→ {message}")
    
    def test_health_check(self) -> bool:
        """Test health endpoint"""
        self.print_header("1. Testing Health Check Endpoint")
        
        try:
            response = self.session.get(f"{self.api_url}/health", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                self.print_success(f"Health check passed")
                print(f"  Status: {data.get('status')}")
                print(f"  Message: {data.get('message')}")
                print(f"  Model Loaded: {data.get('model_loaded')}")
                return True
            else:
                self.print_error(f"HTTP {response.status_code}: {response.text}")
                return False
        except requests.exceptions.ConnectionError:
            self.print_error("Connection refused. Is the API running?")
            return False
        except Exception as e:
            self.print_error(f"Error: {e}")
            return False
    
    def test_root_endpoint(self) -> bool:
        """Test root endpoint"""
        self.print_header("2. Testing Root Endpoint")
        
        try:
            response = self.session.get(f"{self.api_url}/", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                self.print_success("Root endpoint works")
                print(f"  Name: {data.get('name')}")
                print(f"  Version: {data.get('version')}")
                print(f"  Description: {data.get('description')}")
                return True
            else:
                self.print_error(f"HTTP {response.status_code}")
                return False
        except Exception as e:
            self.print_error(f"Error: {e}")
            return False
    
    def test_tts_single(self, text: str = "Hello, this is a test of the ChatTTS API.") -> bool:
        """Test single text-to-speech endpoint"""
        self.print_header("3. Testing Single Text-to-Speech Endpoint")
        
        try:
            self.print_info(f"Input text: '{text}'")
            
            payload = {
                "text": text,
                "language": "en",
                "skip_refine_text": False,
                "temperature": 0.3,
                "top_p": 0.7,
                "top_k": 20
            }
            
            print(f"\n  Request payload: {json.dumps(payload, indent=2)}")
            
            response = self.session.post(
                f"{self.api_url}/tts",
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                if response.headers.get('content-type') == 'audio/mpeg':
                    audio_size = len(response.content)
                    self.print_success(f"Audio generated successfully")
                    print(f"  Audio size: {audio_size / 1024:.2f} KB")
                    print(f"  Content-Type: {response.headers.get('content-type')}")
                    
                    # Save audio
                    output_file = "test_output.mp3"
                    with open(output_file, 'wb') as f:
                        f.write(response.content)
                    print(f"  Saved to: {output_file}")
                    
                    return True
                else:
                    self.print_error(f"Unexpected content type: {response.headers.get('content-type')}")
                    return False
            else:
                error_data = response.json() if response.headers.get('content-type') == 'application/json' else response.text
                self.print_error(f"HTTP {response.status_code}: {error_data}")
                return False
        
        except requests.exceptions.Timeout:
            self.print_error("Request timed out. Generation may take a while on first run.")
            return False
        except Exception as e:
            self.print_error(f"Error: {e}")
            return False
    
    def test_tts_batch(self, texts: Optional[list] = None) -> bool:
        """Test batch text-to-speech endpoint"""
        self.print_header("4. Testing Batch Text-to-Speech Endpoint")
        
        if texts is None:
            texts = [
                "This is the first test sentence.",
                "This is the second test sentence.",
                "This is the third test sentence."
            ]
        
        try:
            self.print_info(f"Number of texts: {len(texts)}")
            for i, text in enumerate(texts, 1):
                print(f"  {i}. {text}")
            
            response = self.session.post(
                f"{self.api_url}/tts-batch",
                json=texts,
                timeout=120
            )
            
            if response.status_code == 200:
                data = response.json()
                self.print_success("Batch request processed successfully")
                print(f"  Status: {data.get('status')}")
                print(f"  Message: {data.get('message')}")
                print(f"  Count: {data.get('count')}")
                return True
            else:
                error_data = response.json() if response.headers.get('content-type') == 'application/json' else response.text
                self.print_error(f"HTTP {response.status_code}: {error_data}")
                return False
        
        except requests.exceptions.Timeout:
            self.print_error("Request timed out. Batch processing may take longer.")
            return False
        except Exception as e:
            self.print_error(f"Error: {e}")
            return False
    
    def test_invalid_request(self) -> bool:
        """Test error handling with invalid request"""
        self.print_header("5. Testing Error Handling (Invalid Request)")
        
        try:
            payload = {
                "text": "",  # Empty text - should fail
                "language": "en"
            }
            
            response = self.session.post(
                f"{self.api_url}/tts",
                json=payload,
                timeout=10
            )
            
            if response.status_code != 200:
                data = response.json()
                self.print_success("Error handling works correctly")
                print(f"  Status Code: {response.status_code}")
                print(f"  Error: {data.get('detail')}")
                return True
            else:
                self.print_error("API should have rejected empty text")
                return False
        
        except Exception as e:
            self.print_error(f"Error: {e}")
            return False
    
    def test_api_documentation(self) -> bool:
        """Test API documentation endpoints"""
        self.print_header("6. Testing API Documentation Endpoints")
        
        try:
            # Test Swagger UI
            response = self.session.get(f"{self.api_url}/docs", timeout=10)
            if response.status_code == 200:
                self.print_success("Swagger UI (/docs) is accessible")
            else:
                self.print_error(f"Swagger UI failed with status {response.status_code}")
                return False
            
            # Test ReDoc
            response = self.session.get(f"{self.api_url}/redoc", timeout=10)
            if response.status_code == 200:
                self.print_success("ReDoc (/redoc) is accessible")
            else:
                self.print_error(f"ReDoc failed with status {response.status_code}")
                return False
            
            return True
        
        except Exception as e:
            self.print_error(f"Error: {e}")
            return False
    
    def run_all_tests(self) -> bool:
        """Run all tests"""
        print("\n" + "="*60)
        print("  ChatTTS API Test Suite")
        print("="*60)
        
        tests = [
            ("Health Check", self.test_health_check),
            ("Root Endpoint", self.test_root_endpoint),
            ("API Documentation", self.test_api_documentation),
            ("Invalid Request", self.test_invalid_request),
            ("Single TTS", self.test_tts_single),
            ("Batch TTS", self.test_tts_batch),
        ]
        
        results = []
        
        for test_name, test_func in tests:
            try:
                result = test_func()
                results.append((test_name, result))
                time.sleep(1)  # Add delay between tests
            except KeyboardInterrupt:
                print("\n\nTest interrupted by user")
                break
            except Exception as e:
                print(f"\nUnexpected error in {test_name}: {e}")
                results.append((test_name, False))
        
        # Print summary
        self.print_header("Test Summary")
        
        passed = sum(1 for _, result in results if result)
        total = len(results)
        
        for test_name, result in results:
            status = "✓ PASS" if result else "✗ FAIL"
            print(f"{status}: {test_name}")
        
        print(f"\nTotal: {passed}/{total} tests passed")
        
        if passed == total:
            self.print_success("All tests passed!")
            return True
        else:
            self.print_error(f"{total - passed} test(s) failed")
            return False


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='ChatTTS API Test Suite',
        epilog="""
Examples:
  python test_api_manual.py              # Run all tests
  python test_api_manual.py --health     # Run only health check
  python test_api_manual.py --url http://api.example.com:8000
        """
    )
    
    parser.add_argument('--url', default='http://localhost:8000',
                       help='API URL (default: http://localhost:8000)')
    parser.add_argument('--health', action='store_true',
                       help='Run only health check')
    parser.add_argument('--root', action='store_true',
                       help='Run only root endpoint test')
    parser.add_argument('--tts', action='store_true',
                       help='Run only TTS test')
    parser.add_argument('--batch', action='store_true',
                       help='Run only batch test')
    parser.add_argument('--invalid', action='store_true',
                       help='Run only invalid request test')
    parser.add_argument('--docs', action='store_true',
                       help='Run only docs test')
    
    args = parser.parse_args()
    
    tester = APITester(args.url)
    
    try:
        if args.health:
            return tester.test_health_check()
        elif args.root:
            return tester.test_root_endpoint()
        elif args.tts:
            return tester.test_tts_single()
        elif args.batch:
            return tester.test_tts_batch()
        elif args.invalid:
            return tester.test_invalid_request()
        elif args.docs:
            return tester.test_api_documentation()
        else:
            return tester.run_all_tests()
    
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
