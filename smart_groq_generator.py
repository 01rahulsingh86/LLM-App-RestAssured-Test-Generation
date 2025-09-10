#!/usr/bin/env python3
"""
Enhanced Groq Generator with Intelligent Rate Limiting and Batch Processing
Handles Groq's free tier limitations gracefully
"""

import os
import json
import requests
from pathlib import Path
import time
import sys
import math
from datetime import datetime, timedelta

class SmartGroqClient:
    """Enhanced Groq client with intelligent rate limiting"""
    
    def __init__(self, api_key: str, model: str = "mixtral-8x7b-32768"):
        self.api_key = api_key
        self.base_url = "https://api.groq.com/openai/v1"
        self.model = model
        
        # Rate limiting tracking
        self.tokens_used = 0
        self.request_count = 0
        self.window_start = datetime.now()
        self.last_request_time = None
        
        # Model-specific limits (tokens per minute)
        self.model_limits = {
            "llama-3.3-70b-versatile": 12000,
            "llama3-70b-8192": 6000,
            "llama3-8b-8192": 30000,
            "mixtral-8x7b-32768": 20000,
            "gemma2-9b-it": 30000,
            "gemma-7b-it": 30000
        }
        
        self.current_limit = self.model_limits.get(model, 12000)
        print(f"🎯 Using {model} with {self.current_limit:,} TPM limit")
    
    def estimate_tokens(self, text: str) -> int:
        """Rough token estimation (1 token ≈ 4 characters)"""
        return len(text) // 4
    
    def check_rate_limit(self, estimated_tokens: int) -> bool:
        """Check if we're approaching rate limits"""
        now = datetime.now()
        
        # Reset window if it's been more than a minute
        if (now - self.window_start).seconds >= 60:
            self.tokens_used = 0
            self.request_count = 0
            self.window_start = now
        
        # Check if adding this request would exceed limits
        return (self.tokens_used + estimated_tokens) < (self.current_limit * 0.9)  # 90% safety margin
    
    def smart_delay(self):
        """Calculate intelligent delay based on usage"""
        if self.last_request_time:
            elapsed = (datetime.now() - self.last_request_time).total_seconds()
            if elapsed < 2:  # Minimum 2 seconds between requests
                delay = 2 - elapsed
                print(f"⏳ Smart delay: {delay:.1f}s")
                time.sleep(delay)
    
    def generate(self, prompt: str, max_tokens: int = 3000) -> str:
        """Generate with intelligent rate limiting"""
        estimated_tokens = self.estimate_tokens(prompt) + max_tokens
        
        # Check rate limits
        if not self.check_rate_limit(estimated_tokens):
            wait_time = 70 - (datetime.now() - self.window_start).seconds
            if wait_time > 0:
                print(f"🚦 Rate limit prevention: waiting {wait_time}s for window reset...")
                time.sleep(wait_time)
                self.tokens_used = 0
                self.request_count = 0
                self.window_start = datetime.now()
        
        # Smart delay between requests
        self.smart_delay()
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": [
                {
                    "role": "system", 
                    "content": "You are an expert Java test automation engineer. Generate clean, production-ready Java code with comprehensive test coverage.Output plain Java only: no Markdown fences, no backticks, no emojis.Always include proper imports and follow Java best practices. Be concise but complete."
                },
                {"role": "user", "content": prompt}
            ],
            "max_tokens": max_tokens,
            "temperature": 0.1
        }
        
        for attempt in range(5):  # Increased retry attempts
            try:
                response = requests.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=data,
                    timeout=60
                )
                
                self.last_request_time = datetime.now()
                self.request_count += 1
                
                if response.status_code == 200:
                    result = response.json()
                    content = result["choices"][0]["message"]["content"].strip()
                    self.tokens_used += self.estimate_tokens(content)
                    return content
                
                elif response.status_code == 429:
                    # Parse the rate limit response
                    try:
                        error_data = response.json()
                        error_message = error_data.get("error", {}).get("message", "")
                        
                        # Extract suggested wait time
                        if "try again in" in error_message:
                            import re
                            wait_match = re.search(r"try again in (\d+(?:\.\d+)?)", error_message)
                            if wait_match:
                                wait_time = float(wait_match.group(1)) + 1  # Add 1 second buffer
                                print(f"🚦 Rate limited - waiting {wait_time:.1f}s as suggested by API")
                                time.sleep(wait_time)
                                continue
                    except:
                        pass
                    
                    # Default exponential backoff
                    wait_time = min(60, 5 * (2 ** attempt))  # Max 60 seconds
                    print(f"🚦 Rate limited (attempt {attempt + 1}) - waiting {wait_time}s")
                    time.sleep(wait_time)
                    continue
                    
                else:
                    print(f"❌ API Error {response.status_code}: {response.text[:200]}")
                    if attempt < 4:
                        time.sleep(2 ** attempt)
                        continue
                    else:
                        raise Exception(f"API error: {response.status_code}")
                        
            except requests.exceptions.Timeout:
                print(f"⏳ Timeout (attempt {attempt + 1})")
                time.sleep(2 ** attempt)
            except Exception as e:
                print(f"🌐 Error (attempt {attempt + 1}): {str(e)}")
                time.sleep(2 ** attempt)
        
        raise Exception("Failed to get response after 5 attempts")

class BatchTestGenerator:
    """Generator that processes tests in batches to handle rate limits"""
    
    def __init__(self, groq_client, base_url: str):
        self.llm_client = groq_client
        self.base_url = base_url.rstrip('/')
        self.swagger_spec = None
        self.endpoints = []
        self.failed_endpoints = []
    
    def load_swagger_spec(self, spec_url: str):
        """Load Swagger spec with validation"""
        print(f"📋 Loading Swagger specification...")
        
        # Fix common URL issues
        if spec_url == "https://petstore.swagger.io/":
            spec_url = "https://petstore.swagger.io/v2/swagger.json"
        
        try:
            response = requests.get(spec_url, timeout=30)
            response.raise_for_status()
            
            self.swagger_spec = response.json()
            paths_count = len(self.swagger_spec.get('paths', {}))
            print(f"✅ Loaded {paths_count} API paths")
            
            return self.swagger_spec
            
        except Exception as e:
            print(f"❌ Error loading Swagger spec: {e}")
            raise
    
    def parse_endpoints(self):
        """Parse endpoints into batches"""
        paths = self.swagger_spec.get('paths', {})
        self.endpoints = []
        
        for path, methods in paths.items():
            for method, operation in methods.items():
                if method.upper() in ['GET', 'POST', 'PUT', 'DELETE', 'PATCH']:
                    self.endpoints.append({
                        'path': path,
                        'method': method.upper(),
                        'operation_id': operation.get('operationId', f"{method}_{path.replace('/', '_').replace('{', '').replace('}', '')}"),
                        'operation': operation
                    })
        
        print(f"📊 Found {len(self.endpoints)} endpoints to process")
        return self.endpoints
    
    def generate_base_files(self):
        """Generate base classes with optimized prompts"""
        print("🏗️  Generating base classes...")
        
        # Generate BaseApiTest with shorter prompt
        base_prompt = f'''Create BaseApiTest class for RestAssured TestNG:

Package: com.example.api.tests
Base URL: {self.base_url}

Include:
- @BeforeSuite/@AfterSuite setup
- RestAssured configuration 
- Authentication (Bearer token from system property)
- Resource cleanup tracking
- Helper methods: getAuthenticatedRequest(), addResourceForCleanup()

Generate complete Java class with imports.'''
        
        base_code = self.llm_client.generate(base_prompt, max_tokens=2500)
        
        # Generate TestDataFactory with shorter prompt
        factory_prompt = '''Create TestDataFactory class for API test data:

Package: com.example.api.tests

Include:
- Faker for realistic data
- createValidUser(), createValidPet(), createValidOrder() -> JSONObject
- createInvalidUser() -> JSONObject  
- generateRandomString(), generateRandomEmail()
- Data for common API entities

Generate complete Java class with imports.'''
        
        factory_code = self.llm_client.generate(factory_prompt, max_tokens=2500)
        
        return base_code, factory_code
    
    def generate_endpoint_test_optimized(self, endpoint):
        """Generate test with optimized, shorter prompt"""
        operation_id = endpoint['operation_id'].replace('_', ' ').title().replace(' ', '')
        class_name = f"{operation_id}Test"
        
        # Much shorter, focused prompt
        prompt = f'''Create RestAssured TestNG test class:

Class: {class_name} extends BaseApiTest
Package: com.example.api.tests
Endpoint: {endpoint['method']} {endpoint['path']}

Include:
- @Test methods for success/error scenarios
- Use TestDataFactory for data
- RestAssured assertions
- Resource cleanup

Generate complete Java class.'''
        
        return self.llm_client.generate(prompt, max_tokens=2000)  # Reduced token limit
    
    def generate_in_batches(self, batch_size=5):
        """Generate tests in small batches with progress tracking"""
        if not self.endpoints:
            self.parse_endpoints()
        
        output_dir = Path("./src/test/java/com/example/api/tests")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        generated_files = []
        
        # Generate base files first
        try:
            print("🏗️  Generating foundation classes...")
            base_code, factory_code = self.generate_base_files()
            
            with open(output_dir / "BaseApiTest.java", 'w') as f:
                f.write(base_code)
            with open(output_dir / "TestDataFactory.java", 'w') as f:
                f.write(factory_code)
            
            generated_files.extend(["BaseApiTest.java", "TestDataFactory.java"])
            print("✅ Generated base classes")
            
        except Exception as e:
            print(f"❌ Failed to generate base classes: {e}")
            return generated_files
        
        # Process endpoints in batches
        total_endpoints = len(self.endpoints)
        batches = [self.endpoints[i:i + batch_size] for i in range(0, total_endpoints, batch_size)]
        
        print(f"\n🧪 Processing {total_endpoints} endpoints in {len(batches)} batches of {batch_size}")
        
        for batch_num, batch in enumerate(batches, 1):
            print(f"\n📦 Batch {batch_num}/{len(batches)} ({len(batch)} endpoints)")
            
            for i, endpoint in enumerate(batch, 1):
                endpoint_num = (batch_num - 1) * batch_size + i
                print(f"  [{endpoint_num}/{total_endpoints}] {endpoint['method']} {endpoint['path']}")
                
                try:
                    test_code = self.generate_endpoint_test_optimized(endpoint)
                    
                    operation_id = endpoint['operation_id'].replace('_', ' ').title().replace(' ', '')
                    class_name = f"{operation_id}Test"
                    filename = f"{class_name}.java"
                    
                    with open(output_dir / filename, 'w') as f:
                        f.write(test_code)
                    
                    generated_files.append(filename)
                    print(f"    ✅ Generated {filename}")
                    
                except Exception as e:
                    print(f"    ❌ Failed: {str(e)[:100]}...")
                    self.failed_endpoints.append(endpoint)
                    continue
            
            # Inter-batch delay
            if batch_num < len(batches):
                print(f"⏸️  Batch complete - cooling down for 10s...")
                time.sleep(10)
        
        # Generate TestNG suite
        self.generate_testng_suite(generated_files)
        
        # Summary
        success_count = len(generated_files) - 2  # Subtract base classes
        failed_count = len(self.failed_endpoints)
        
        print(f"\n🎯 Generation Summary:")
        print(f"✅ Successful: {success_count} endpoint tests")
        print(f"❌ Failed: {failed_count} endpoint tests")
        print(f"📁 Total files: {len(generated_files)}")
        
        if self.failed_endpoints:
            print(f"\n⚠️  Failed endpoints:")
            for ep in self.failed_endpoints:
                print(f"   - {ep['method']} {ep['path']}")
            print("💡 You can retry these manually or increase delays")
        
        return generated_files
    
    def generate_testng_suite(self, generated_files):
        """Generate TestNG suite XML"""
        suite_xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<suite name="API Test Suite - Groq Generated" parallel="methods" thread-count="3">
    <parameter name="baseUrl" value="{self.base_url}"/>
    
    <test name="API Integration Tests">
        <classes>'''
        
        for filename in generated_files:
            if filename.endswith('Test.java'):
                class_name = filename.replace('.java', '')
                suite_xml += f'\n            <class name="com.example.api.tests.{class_name}"/>'
        
        suite_xml += '''
        </classes>
    </test>
</suite>'''
        
        resources_dir = Path("./src/main/resources")
        resources_dir.mkdir(parents=True, exist_ok=True)
        
        with open(resources_dir / "testng.xml", 'w') as f:
            f.write(suite_xml)
        
        print("✅ Generated testng.xml")

def create_resume_script(failed_endpoints):
    """Create script to resume failed generations"""
    if not failed_endpoints:
        return
    
    script_content = f'''#!/usr/bin/env python3
"""Resume script for failed endpoint generation"""

failed_endpoints = {failed_endpoints}

print("🔄 Resuming generation for {len(failed_endpoints)} failed endpoints")
print("💡 Consider switching to a model with higher rate limits:")
print("   - mixtral-8x7b-32768 (20K TPM)")
print("   - llama3-8b-8192 (30K TPM)")
print("   - gemma2-9b-it (30K TPM)")

# You can run the generator again with these specific endpoints
# or manually create test classes for them
'''
    
    with open("resume_failed.py", "w") as f:
        f.write(script_content)
    
    print("📝 Created resume_failed.py for failed endpoints")

def main_with_smart_rate_limiting():
    """Main function with intelligent rate limiting"""
    print("🚀 Smart Groq Generator - Rate Limit Optimized")
    print("=" * 60)
    
    # Get inputs
    swagger_url = input("Swagger URL (default: petstore): ").strip() or "https://petstore.swagger.io/v2/swagger.json"
    base_url = input("Base URL (default: petstore): ").strip() or "https://petstore.swagger.io/v2"
    groq_key = input("Groq API key: ").strip()
    
    if not groq_key:
        print("❌ Groq API key required!")
        return
    
    # Model selection with rate limit info
    print("\n🤖 Models (with rate limits):")
    print("1. mixtral-8x7b-32768 (20,000 TPM) ⭐ Recommended")
    print("2. llama3-8b-8192 (30,000 TPM) ⚡ Fastest")  
    print("3. gemma2-9b-it (30,000 TPM) 🔥 High Limit")
    print("4. llama-3.3-70b-versatile (12,000 TPM) ⚠️ Lowest Limit")
    print("5. llama3-70b-8192 (6,000 TPM) ⚠️ Very Low Limit")
    
    choice = input("\nSelect model (1-5, default 1): ").strip() or "1"
    models = {
        "1": "mixtral-8x7b-32768",
        "2": "llama3-8b-8192", 
        "3": "gemma2-9b-it",
        "4": "llama-3.3-70b-versatile",
        "5": "llama3-70b-8192"
    }
    
    selected_model = models.get(choice, models["1"])
    
    # Batch size based on model
    if "70b" in selected_model:
        batch_size = 3  # Smaller batches for powerful models (higher token usage)
    else:
        batch_size = 5  # Larger batches for efficient models
    
    print(f"\n🎯 Using {selected_model} with batch size {batch_size}")
    
    # Setup project
    setup_project_structure(base_url)
    
    # Initialize generator
    client = SmartGroqClient(groq_key, selected_model)
    generator = BatchTestGenerator(client, base_url)
    
    try:
        # Load spec and generate
        generator.load_swagger_spec(swagger_url)
        generated_files = generator.generate_in_batches(batch_size)
        
        # Create additional files
        create_run_scripts(base_url)
        create_resume_script(generator.failed_endpoints)
        
        print(f"\n🎉 Smart generation completed!")
        print(f"📊 Generated {len(generated_files)} files")
        print(f"⚡ Model: {selected_model}")
        
        if generator.failed_endpoints:
            print(f"\n⚠️  {len(generator.failed_endpoints)} endpoints failed due to rate limits")
            print("💡 Solutions:")
            print("   1. Run resume_failed.py later") 
            print("   2. Switch to higher-limit model")
            print("   3. Upgrade to Groq paid tier")
        
        print("\n🚀 Next: export API_TOKEN='your-token' && ./run-tests.sh")
        
    except Exception as e:
        print(f"❌ Generation failed: {e}")

def setup_project_structure(base_url):
    """Create basic project structure"""
    Path("src/test/java/com/example/api/tests").mkdir(parents=True, exist_ok=True)
    Path("src/main/resources").mkdir(parents=True, exist_ok=True)
    
    # Simple POM
    pom = f'''<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0">
    <modelVersion>4.0.0</modelVersion>
    <groupId>com.example</groupId>
    <artifactId>api-tests</artifactId>
    <version>1.0.0</version>
    
    <properties>
        <maven.compiler.source>11</maven.compiler.source>
        <maven.compiler.target>11</maven.compiler.target>
    </properties>
    
    <dependencies>
        <dependency>
            <groupId>org.testng</groupId>
            <artifactId>testng</artifactId>
            <version>7.8.0</version>
        </dependency>
        <dependency>
            <groupId>io.rest-assured</groupId>
            <artifactId>rest-assured</artifactId>
            <version>5.3.2</version>
        </dependency>
        <dependency>
            <groupId>org.json</groupId>
            <artifactId>json</artifactId>
            <version>20230618</version>
        </dependency>
        <dependency>
            <groupId>com.github.javafaker</groupId>
            <artifactId>javafaker</artifactId>
            <version>1.0.2</version>
        </dependency>
    </dependencies>
    
    <build>
        <plugins>
            <plugin>
                <groupId>org.apache.maven.plugins</groupId>
                <artifactId>maven-surefire-plugin</artifactId>
                <version>3.1.2</version>
                <configuration>
                    <suiteXmlFiles>
                        <suiteXmlFile>src/main/resources/testng.xml</suiteXmlFile>
                    </suiteXmlFiles>
                    <systemPropertyVariables>
                        <baseUrl>{base_url}</baseUrl>
                    </systemPropertyVariables>
                </configuration>
            </plugin>
        </plugins>
    </build>
</project>'''
    
    with open("pom.xml", "w") as f:
        f.write(pom)

def create_run_scripts(base_url):
    """Create simple run script"""
    script = f'''#!/bin/bash
echo "🧪 Running Generated API Tests"
echo "Base URL: {base_url}"

export API_TOKEN="${{API_TOKEN:-demo-token}}"
echo "🔑 API Token: ${{API_TOKEN:0:8}}..."

mvn clean test -DbaseUrl="{base_url}" -DapiToken="$API_TOKEN"

echo "📊 Results in target/surefire-reports/"
'''
    
    with open("run-tests.sh", "w") as f:
        f.write(script)
    os.chmod("run-tests.sh", 0o755)

if __name__ == "__main__":
    main_with_smart_rate_limiting()
