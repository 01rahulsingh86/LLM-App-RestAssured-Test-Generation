#!/usr/bin/env python3
"""
Swagger to RestAssured TestNG Generator with Groq LLM
Updated to use Groq instead of OpenAI for faster and more cost-effective generation
"""

import os
import json
import requests
from pathlib import Path
import time

class GroqClient:
    """
    Groq API client for LLM-powered test generation
    """
    def __init__(self, api_key: str, model: str = "llama-3.3-70b-versatile"):
        self.api_key = api_key
        self.base_url = "https://api.groq.com/openai/v1"
        self.model = model  # Popular Groq models: mixtral-8x7b-32768, llama2-70b-4096, gemma-7b-it
        
    def generate(self, prompt: str, max_tokens: int = 4000) -> str:
        """Generate response using Groq API"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": [
                {
                    "role": "system", 
                    "content": "You are an expert Java test automation engineer specializing in RestAssured and TestNG. Generate clean, production-ready Java code with comprehensive test coverage. Follow Java best practices and include proper error handling."
                },
                {"role": "user", "content": prompt}
            ],
            "max_tokens": max_tokens,
            "temperature": 0.1,
            "top_p": 0.9,
            "stream": False
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                return result["choices"][0]["message"]["content"].strip()
            else:
                print(f"❌ Groq API Error: {response.status_code}")
                print(f"Response: {response.text}")
                raise Exception(f"Groq API error: {response.status_code} - {response.text}")
                
        except requests.exceptions.Timeout:
            raise Exception("Request to Groq API timed out")
        except requests.exceptions.RequestException as e:
            raise Exception(f"Request error: {str(e)}")

class SwaggerTestGenerator:
    """Enhanced Swagger Test Generator using Groq"""
    
    def __init__(self, groq_client, base_url: str = ""):
        self.llm_client = groq_client
        self.base_url = base_url
        self.swagger_spec = None
        self.endpoints = []
        
    def load_swagger_spec(self, spec_path_or_url: str) -> dict:
        """Load Swagger spec from file or URL"""
        print(f"📋 Loading Swagger specification from: {spec_path_or_url}")
        
        try:
            if spec_path_or_url.startswith(('http://', 'https://')):
                response = requests.get(spec_path_or_url, timeout=30)
                response.raise_for_status()
                content = response.text
            else:
                with open(spec_path_or_url, 'r') as f:
                    content = f.read()
            
            # Try JSON first, then YAML
            try:
                self.swagger_spec = json.loads(content)
            except json.JSONDecodeError:
                import yaml
                self.swagger_spec = yaml.safe_load(content)
            
            print(f"✅ Successfully loaded Swagger spec with {len(self.swagger_spec.get('paths', {}))} paths")
            return self.swagger_spec
            
        except Exception as e:
            print(f"❌ Error loading Swagger spec: {e}")
            raise

    def parse_endpoints(self) -> list:
        """Parse all endpoints from the Swagger spec"""
        if not self.swagger_spec:
            raise ValueError("Swagger spec not loaded")
        
        paths = self.swagger_spec.get('paths', {})
        self.endpoints = []
        
        for path, methods in paths.items():
            for method, operation in methods.items():
                if method.upper() in ['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'HEAD', 'OPTIONS']:
                    endpoint = {
                        'path': path,
                        'method': method.upper(),
                        'operation_id': operation.get('operationId', f"{method}_{path.replace('/', '_')}"),
                        'summary': operation.get('summary', ''),
                        'parameters': operation.get('parameters', []),
                        'request_body': operation.get('requestBody'),
                        'responses': operation.get('responses', {}),
                        'tags': operation.get('tags', [])
                    }
                    self.endpoints.append(endpoint)
        
        print(f"📊 Parsed {len(self.endpoints)} endpoints")
        return self.endpoints

    def generate_base_test_class(self) -> str:
        """Generate base test class with Groq"""
        security_schemes = self.swagger_spec.get('components', {}).get('securitySchemes', {})
        
        prompt = f'''
Create a comprehensive BaseApiTest class for RestAssured TestNG API testing.

API Configuration:
- Base URL: {self.base_url}
- Title: {self.swagger_spec.get('info', {}).get('title', 'API')}
- Version: {self.swagger_spec.get('info', {}).get('version', '1.0')}
- Security Schemes: {json.dumps(security_schemes, indent=2) if security_schemes else 'None'}

Requirements:
1. Package: com.example.api.tests
2. Class extends nothing (base class)
3. @BeforeSuite and @AfterSuite methods for global setup/cleanup
4. RestAssured configuration with base URI, timeouts, logging
5. Authentication setup methods (Bearer token, API key, etc.)
6. Resource cleanup tracking and automated cleanup
7. Utility methods for common API operations
8. Request specification builders
9. Response validation helpers
10. Test data management utilities
11. Proper error handling and logging
12. Performance measurement utilities

Include all necessary imports and make it production-ready.
Generate ONLY the Java class code, no explanations.
'''
        
        print("🏗️  Generating BaseApiTest class with Groq...")
        return self.llm_client.generate(prompt, max_tokens=3500)

    def generate_test_data_factory(self) -> str:
        """Generate test data factory with Groq"""
        schemas = self.swagger_spec.get('components', {}).get('schemas', {})
        
        prompt = f'''
Create a comprehensive TestDataFactory class for generating API test data.

Available Schemas:
{json.dumps(schemas, indent=2)}

Requirements:
1. Package: com.example.api.tests
2. Use Faker library for realistic test data generation
3. Create factory methods for each schema type
4. Generate both valid and invalid test data
5. Include boundary value test data
6. Security test payloads (SQL injection, XSS, etc.)
7. Performance test data (bulk data generation)
8. Random data generation utilities
9. JSON object builders using org.json.JSONObject
10. Array and nested object support
11. Null and empty value testing
12. Unicode and special character testing

Include all necessary imports and make it production-ready.
Generate ONLY the Java class code, no explanations.
'''
        
        print("🏭 Generating TestDataFactory class with Groq...")
        return self.llm_client.generate(prompt, max_tokens=4000)

    def generate_endpoint_test(self, endpoint: dict) -> str:
        """Generate test class for a specific endpoint"""
        components = self.swagger_spec.get('components', {})
        schemas = components.get('schemas', {})
        
        # Create clean class name
        operation_id = endpoint['operation_id']
        class_name = ''.join(word.capitalize() for word in operation_id.replace('_', ' ').split()) + 'Test'
        
        prompt = f'''
Create comprehensive RestAssured TestNG tests for this API endpoint:

Endpoint Details:
- Path: {endpoint['path']}
- Method: {endpoint['method']}
- Operation ID: {endpoint['operation_id']}
- Summary: {endpoint['summary']}
- Tags: {', '.join(endpoint['tags'])}

Parameters:
{json.dumps(endpoint['parameters'], indent=2) if endpoint['parameters'] else 'None'}

Request Body:
{json.dumps(endpoint['request_body'], indent=2) if endpoint['request_body'] else 'None'}

Response Definitions:
{json.dumps(endpoint['responses'], indent=2)}

Available Schemas:
{json.dumps(schemas, indent=2)}

Requirements:
1. Class name: {class_name}
2. Package: com.example.api.tests
3. Extends BaseApiTest
4. Include comprehensive test coverage:
   - Happy path tests (success scenarios)
   - Error handling tests (4xx, 5xx responses)
   - Validation error tests (invalid payloads)
   - Authentication/authorization tests
   - Boundary value tests
   - Security tests (if applicable)
   - Performance tests (response time validation)
5. Use TestNG @DataProvider for parameterized tests
6. Use TestDataFactory for test data generation
7. Proper assertions for status codes, headers, response body
8. JSON schema validation where applicable
9. Resource cleanup using BaseApiTest utilities
10. Meaningful test method names and documentation
11. Concurrent testing support where appropriate
12. Retry logic for flaky scenarios

Base URL: {self.base_url}

Generate ONLY the complete Java class code with all imports and annotations.
'''
        
        return self.llm_client.generate(prompt, max_tokens=4000)

    def generate_all_tests(self, output_dir: str = "./src/test/java/com/example/api/tests"):
        """Generate all test files using Groq"""
        if not self.endpoints:
            self.parse_endpoints()
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        generated_files = []
        
        try:
            # Generate base test class
            print("🏗️  Generating BaseApiTest...")
            base_class = self.generate_base_test_class()
            base_file = output_path / "BaseApiTest.java"
            with open(base_file, 'w', encoding='utf-8') as f:
                f.write(base_class)
            generated_files.append("BaseApiTest.java")
            print("✅ Generated BaseApiTest.java")
            
            # Small delay to avoid rate limits
            time.sleep(1)
            
            # Generate test data factory
            print("🏭 Generating TestDataFactory...")
            data_factory = self.generate_test_data_factory()
            factory_file = output_path / "TestDataFactory.java"
            with open(factory_file, 'w', encoding='utf-8') as f:
                f.write(data_factory)
            generated_files.append("TestDataFactory.java")
            print("✅ Generated TestDataFactory.java")
            
            # Generate tests for each endpoint
            total_endpoints = len(self.endpoints)
            for i, endpoint in enumerate(self.endpoints, 1):
                print(f"🧪 Generating test {i}/{total_endpoints}: {endpoint['method']} {endpoint['path']}")
                
                try:
                    test_code = self.generate_endpoint_test(endpoint)
                    
                    # Create clean filename
                    operation_id = endpoint['operation_id']
                    class_name = ''.join(word.capitalize() for word in operation_id.replace('_', ' ').split()) + 'Test'
                    filename = f"{class_name}.java"
                    
                    test_file = output_path / filename
                    with open(test_file, 'w', encoding='utf-8') as f:
                        f.write(test_code)
                    
                    generated_files.append(filename)
                    print(f"    ✅ Generated {filename}")
                    
                    # Add delay to avoid rate limiting
                    time.sleep(0.5)
                    
                except Exception as e:
                    print(f"    ❌ Error generating test for {endpoint['path']}: {e}")
                    continue
            
            # Generate TestNG suite XML
            self.generate_testng_suite(output_path, generated_files)
            
            print(f"\n🎉 Successfully generated {len(generated_files)} test files!")
            print(f"📁 Output directory: {output_path.absolute()}")
            
            return generated_files
            
        except Exception as e:
            print(f"❌ Error during test generation: {e}")
            raise

    def generate_testng_suite(self, output_path: Path, generated_files: list):
        """Generate TestNG suite XML file"""
        print("📋 Generating TestNG suite XML...")
        
        suite_xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<suite name="API Test Suite" parallel="methods" thread-count="5">
    <parameter name="baseUrl" value="{self.base_url}"/>
    
    <test name="API Integration Tests">
        <classes>'''
        
        # Add all generated test classes
        for filename in generated_files:
            if filename.endswith('Test.java'):
                class_name = filename.replace('.java', '')
                suite_xml += f'\n            <class name="com.example.api.tests.{class_name}"/>'
        
        suite_xml += '''
        </classes>
    </test>
</suite>'''
        
        suite_file = output_path.parent.parent.parent / "resources" / "testng.xml"
        suite_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(suite_file, 'w', encoding='utf-8') as f:
            f.write(suite_xml)
        
        print("✅ Generated testng.xml")

def quick_setup_with_groq():
    """Quick setup function using Groq"""
    print("🚀 Swagger to RestAssured TestNG Generator - Groq Edition")
    print("=" * 70)
    
    # Get user inputs
    swagger_url = input("Enter Swagger/OpenAPI URL or file path: ").strip()
    if not swagger_url:
        print("❌ Swagger URL is required!")
        return
    
    base_url = input("Enter API base URL (e.g., https://api.example.com/v1): ").strip()
    if not base_url:
        print("❌ Base URL is required!")
        return
    
    groq_api_key = input("Enter your Groq API key: ").strip()
    if not groq_api_key:
        print("❌ Groq API key is required!")
        print("💡 Get your free API key from: https://console.groq.com/keys")
        return
    
    # Select Groq model
    print("\n🤖 Available Groq models:")
    models = {
        "1": ("llama-3.3-70b-versatile", "llama-3.3-70b-versatile (Recommended - Fast & Accurate)"),
        "2": ("llama2-70b-4096", "Llama 2 70B (Powerful)"),
        "3": ("gemma-7b-it", "Gemma 7B (Fast)"),
        "4": ("llama3-8b-8192", "Llama 3 8B (Latest)"),
        "5": ("llama3-70b-8192", "Llama 3 70B (Most Powerful)")
    }
    
    for key, (model_id, description) in models.items():
        print(f"  {key}. {description}")
    
    model_choice = input("\nSelect model (1-5, default 1): ").strip() or "1"
    selected_model = models.get(model_choice, models["1"])[0]
    
    print(f"\n🔧 Using model: {selected_model}")
    
    # Create project structure
    print("\n📁 Setting up project structure...")
    
    directories = [
        "src/test/java/com/example/api/tests",
        "src/main/resources/schemas",
        "src/main/resources/test-data",
        "target/test-reports"
    ]
    
    for dir_path in directories:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    # Create enhanced pom.xml
    print("📄 Creating pom.xml...")
    pom_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 
         http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <groupId>com.example</groupId>
    <artifactId>api-tests-groq</artifactId>
    <version>1.0.0</version>
    <packaging>jar</packaging>
    <name>API Tests Generated with Groq</name>

    <properties>
        <maven.compiler.source>11</maven.compiler.source>
        <maven.compiler.target>11</maven.compiler.target>
        <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
        <testng.version>7.8.0</testng.version>
        <rest-assured.version>5.3.2</rest-assured.version>
        <jackson.version>2.15.2</jackson.version>
        <faker.version>1.0.2</faker.version>
        <allure.version>2.24.0</allure.version>
    </properties>

    <dependencies>
        <!-- TestNG -->
        <dependency>
            <groupId>org.testng</groupId>
            <artifactId>testng</artifactId>
            <version>${{testng.version}}</version>
        </dependency>

        <!-- RestAssured -->
        <dependency>
            <groupId>io.rest-assured</groupId>
            <artifactId>rest-assured</artifactId>
            <version>${{rest-assured.version}}</version>
        </dependency>
        <dependency>
            <groupId>io.rest-assured</groupId>
            <artifactId>json-schema-validator</artifactId>
            <version>${{rest-assured.version}}</version>
        </dependency>
        <dependency>
            <groupId>io.rest-assured</groupId>
            <artifactId>json-path</artifactId>
            <version>${{rest-assured.version}}</version>
        </dependency>

        <!-- JSON Processing -->
        <dependency>
            <groupId>com.fasterxml.jackson.core</groupId>
            <artifactId>jackson-databind</artifactId>
            <version>${{jackson.version}}</version>
        </dependency>
        <dependency>
            <groupId>org.json</groupId>
            <artifactId>json</artifactId>
            <version>20230618</version>
        </dependency>

        <!-- Test Data Generation -->
        <dependency>
            <groupId>com.github.javafaker</groupId>
            <artifactId>javafaker</artifactId>
            <version>${{faker.version}}</version>
        </dependency>

        <!-- Reporting -->
        <dependency>
            <groupId>io.qameta.allure</groupId>
            <artifactId>allure-testng</artifactId>
            <version>${{allure.version}}</version>
        </dependency>

        <!-- Utilities -->
        <dependency>
            <groupId>org.apache.commons</groupId>
            <artifactId>commons-lang3</artifactId>
            <version>3.13.0</version>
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
                        <apiToken>${{apiToken}}</apiToken>
                    </systemPropertyVariables>
                </configuration>
            </plugin>
            <plugin>
                <groupId>io.qameta.allure</groupId>
                <artifactId>allure-maven</artifactId>
                <version>2.12.0</version>
            </plugin>
        </plugins>
    </build>
</project>'''
    
    with open("pom.xml", "w", encoding='utf-8') as f:
        f.write(pom_content)
    
    # Initialize Groq client and generator
    print(f"🤖 Initializing Groq client with {selected_model}...")
    try:
        groq_client = GroqClient(groq_api_key, selected_model)
        generator = SwaggerTestGenerator(groq_client, base_url)
        
        # Load Swagger spec
        generator.load_swagger_spec(swagger_url)
        
        # Generate all tests
        print("⚡ Generating tests with Groq LLM...")
        generated_files = generator.generate_all_tests()
        
        # Create run scripts
        create_run_scripts(base_url)
        
        # Create README
        create_readme(base_url, selected_model, len(generated_files))
        
        print("\n🎉 Setup completed successfully with Groq!")
        print("=" * 70)
        print(f"📊 Generated {len(generated_files)} files")
        print(f"🤖 Used model: {selected_model}")
        print(f"📁 Project location: {os.getcwd()}")
        print()
        print("🚀 Quick start:")
        print("1. Set your API token: export API_TOKEN='your-token'")
        print("2. Run tests: ./run-tests.sh")
        print("3. View results: open target/surefire-reports/index.html")
        print()
        print("💡 Groq benefits:")
        print("  - Faster generation than OpenAI")
        print("  - More cost-effective")
        print("  - High-quality code generation")
        
    except Exception as e:
        print(f"❌ Error during setup: {e}")
        print("💡 Check your Groq API key and internet connection")

def create_run_scripts(base_url: str):
    """Create run scripts for the generated tests"""
    
    # Linux/Mac script
    run_script = f'''#!/bin/bash
echo "🧪 Running API Tests with Groq-Generated Code"
echo "Base URL: {base_url}"
echo "=============================================="

# Check if API token is set
if [ -z "$API_TOKEN" ]; then
    echo "⚠️  API_TOKEN environment variable not set"
    echo "💡 Set it with: export API_TOKEN='your-token'"
    echo "🔄 Using placeholder token for demo"
    export API_TOKEN="demo-token"
fi

echo "🔑 Using API token: ${{API_TOKEN:0:10}}..."

# Run tests with Maven
echo "🚀 Starting test execution..."
mvn clean test -DbaseUrl="{base_url}" -DapiToken="$API_TOKEN"

echo ""
echo "📊 Test Results:"
echo "- Console output above"
echo "- Detailed reports: target/surefire-reports/"
echo "- HTML report: target/surefire-reports/index.html"

# Open results if on macOS
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "🌐 Opening results in browser..."
    open target/surefire-reports/index.html 2>/dev/null || true
fi

echo "✅ Test execution completed!"
'''
    
    with open("run-tests.sh", "w") as f:
        f.write(run_script)
    os.chmod("run-tests.sh", 0o755)
    
    # Windows script
    run_batch = f'''@echo off
echo 🧪 Running API Tests with Groq-Generated Code
echo Base URL: {base_url}
echo ==============================================

REM Check if API token is set
if "%API_TOKEN%"=="" (
    echo ⚠️  API_TOKEN environment variable not set
    echo 💡 Set it with: set API_TOKEN=your-token
    echo 🔄 Using placeholder token for demo
    set API_TOKEN=demo-token
)

echo 🔑 Using API token: %API_TOKEN:~0,10%...

REM Run tests with Maven
echo 🚀 Starting test execution...
mvn clean test -DbaseUrl="{base_url}" -DapiToken="%API_TOKEN%"

echo.
echo 📊 Test Results:
echo - Console output above
echo - Detailed reports: target\\surefire-reports\\
echo - HTML report: target\\surefire-reports\\index.html

echo ✅ Test execution completed!
pause
'''
    
    with open("run-tests.bat", "w") as f:
        f.write(run_batch)

def create_readme(base_url: str, model: str, file_count: int):
    """Create README file"""
    readme = f'''# API Test Suite - Generated with Groq

This test suite was automatically generated using **Groq's {model}** model from your Swagger/OpenAPI specification.

## 🚀 Quick Start

1. **Set API Token**:
   ```bash
   export API_TOKEN="your-actual-api-token"
   ```

2. **Run Tests**:
   ```bash
   ./run-tests.sh          # Linux/Mac
   # or
   run-tests.bat          # Windows
   ```

3. **View Results**:
   - Console output during execution
   - HTML report: `target/surefire-reports/index.html`

## 📊 Generated Files

- **{file_count} test files** created
- **Base URL**: {base_url}
- **LLM Model**: {model}
- **Framework**: RestAssured + TestNG

## 🧪 Test Coverage

✅ **API Endpoint Tests** - All endpoints covered  
✅ **Positive Scenarios** - Happy path testing  
✅ **Negative Testing** - Error handling validation  
✅ **Security Testing** - Input validation & injection tests  
✅ **Performance Testing** - Response time validation  
✅ **Data-Driven Testing** - Multiple test data combinations  

## 🔧 Customization

- **BaseApiTest.java** - Modify authentication & global settings
- **TestDataFactory.java** - Customize test data generation
- **Individual test classes** - Add specific test scenarios

## 📈 Maven Commands

```bash
# Run all tests
mvn test

# Run specific test class  
mvn test -Dtest=CreateUserTest

# Run with custom parameters
mvn test -DbaseUrl=https://staging-api.com -DapiToken=staging-token

# Generate Allure report
mvn allure:report && mvn allure:serve
```

## 🤖 Groq Advantages

- **⚡ Fast Generation** - Quicker than traditional LLMs
- **💰 Cost Effective** - More affordable API pricing  
- **🎯 High Quality** - Production-ready test code
- **🔄 Reliable** - Consistent output quality

## 📞 Support

Generated on: {time.strftime('%Y-%m-%d %H:%M:%S')}  
Model: {model}  
Files: {file_count}

For issues or enhancements, modify the generator script and regenerate.
'''
    
    with open("README.md", "w") as f:
        f.write(readme)

if __name__ == "__main__":
    # Check if requests is available
    try:
        import requests
    except ImportError:
        print("❌ Required package 'requests' not found.")
        print("💡 Install with: pip install requests")
        exit(1)
    
    quick_setup_with_groq()
