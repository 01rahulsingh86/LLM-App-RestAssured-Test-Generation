#!/usr/bin/env python3
"""
Quick Start Script for Swagger to RestAssured TestNG Generator
Run this script to generate tests from your Swagger specification
"""

import os
import json
import requests
from pathlib import Path

# Simple OpenAI client implementation
class SimpleOpenAIClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.openai.com/v1"
    
    def generate(self, prompt: str, max_tokens: int = 4000) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": "gpt-4",
            "messages": [
                {
                    "role": "system", 
                    "content": "You are an expert Java test automation engineer. Generate only clean, production-ready Java code without explanations."
                },
                {"role": "user", "content": prompt}
            ],
            "max_tokens": max_tokens,
            "temperature": 0.1
        }
        
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=data
        )
        
        if response.status_code == 200:
            return response.json()["choices"][0]["message"]["content"]
        else:
            raise Exception(f"OpenAI API error: {response.status_code} - {response.text}")

# Quick setup function
def quick_setup():
    print("🚀 Swagger to RestAssured TestNG Generator - Quick Setup")
    print("=" * 60)
    
    # Get user inputs
    swagger_url = input("Enter Swagger/OpenAPI URL or file path: ").strip()
    base_url = input("Enter API base URL (e.g., https://api.example.com/v1): ").strip()
    api_key = input("Enter your OpenAI API key: ").strip()
    
    if not swagger_url or not base_url or not api_key:
        print("❌ All fields are required!")
        return
    
    print("\n📁 Setting up project structure...")
    
    # Create directories
    directories = [
        "src/test/java/com/example/api/tests",
        "src/main/resources/schemas",
        "src/main/resources/test-data",
        "target/test-reports"
    ]
    
    for dir_path in directories:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    # Create pom.xml
    print("📄 Creating pom.xml...")
    pom_content = '''<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 
         http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <groupId>com.example</groupId>
    <artifactId>api-tests</artifactId>
    <version>1.0.0</version>
    <packaging>jar</packaging>

    <properties>
        <maven.compiler.source>11</maven.compiler.source>
        <maven.compiler.target>11</maven.compiler.target>
        <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
        <testng.version>7.8.0</testng.version>
        <rest-assured.version>5.3.2</rest-assured.version>
    </properties>

    <dependencies>
        <dependency>
            <groupId>org.testng</groupId>
            <artifactId>testng</artifactId>
            <version>${testng.version}</version>
        </dependency>
        <dependency>
            <groupId>io.rest-assured</groupId>
            <artifactId>rest-assured</artifactId>
            <version>${rest-assured.version}</version>
        </dependency>
        <dependency>
            <groupId>io.rest-assured</groupId>
            <artifactId>json-schema-validator</artifactId>
            <version>${rest-assured.version}</version>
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
                        <baseUrl>''' + base_url + '''</baseUrl>
                    </systemPropertyVariables>
                </configuration>
            </plugin>
        </plugins>
    </build>
</project>'''
    
    with open("pom.xml", "w") as f:
        f.write(pom_content)
    
    # Load Swagger spec
    print(f"📋 Loading Swagger specification from: {swagger_url}")
    try:
        if swagger_url.startswith(('http://', 'https://')):
            response = requests.get(swagger_url)
            response.raise_for_status()
            swagger_spec = response.json()
        else:
            with open(swagger_url, 'r') as f:
                swagger_spec = json.load(f)
    except Exception as e:
        print(f"❌ Error loading Swagger spec: {e}")
        return
    
    # Initialize LLM client
    print("🤖 Initializing LLM client...")
    llm_client = SimpleOpenAIClient(api_key)
    
    # Generate base test class
    print("🏗️  Generating BaseApiTest class...")
    base_test_prompt = f'''
Generate a BaseApiTest class for RestAssured TestNG API testing with these requirements:

API Base URL: {base_url}

Include:
1. @BeforeSuite and @AfterSuite methods for global setup/teardown
2. RestAssured configuration with base URI and default settings
3. Authentication setup (Bearer token)
4. Resource cleanup utilities
5. Common helper methods for API testing
6. Logging configuration
7. Test data management

Package: com.example.api.tests
Generate complete Java class with all imports.
'''
    
    try:
        base_test_code = llm_client.generate(base_test_prompt)
        with open("src/test/java/com/example/api/tests/BaseApiTest.java", "w") as f:
            f.write(base_test_code)
        print("✅ Generated BaseApiTest.java")
    except Exception as e:
        print(f"❌ Error generating BaseApiTest: {e}")
        return
    
    # Generate TestDataFactory
    print("🏭 Generating TestDataFactory class...")
    schemas = swagger_spec.get('components', {}).get('schemas', {})
    data_factory_prompt = f'''
Generate a TestDataFactory class for creating test data based on these schemas:

Schemas: {json.dumps(schemas, indent=2)}

Include:
1. Methods to create valid test data for each schema
2. Methods to create invalid test data for negative testing
3. Boundary value test data generation
4. Random data generation utilities
5. Faker library integration for realistic data

Package: com.example.api.tests
Generate complete Java class with all imports.
'''
    
    try:
        data_factory_code = llm_client.generate(data_factory_prompt)
        with open("src/test/java/com/example/api/tests/TestDataFactory.java", "w") as f:
            f.write(data_factory_code)
        print("✅ Generated TestDataFactory.java")
    except Exception as e:
        print(f"❌ Error generating TestDataFactory: {e}")
    
    # Generate tests for each endpoint
    paths = swagger_spec.get('paths', {})
    test_count = 0
    
    print(f"🧪 Generating tests for {len(paths)} API endpoints...")
    
    for path, methods in paths.items():
        for method, operation in methods.items():
            if method.upper() in ['GET', 'POST', 'PUT', 'DELETE', 'PATCH']:
                test_count += 1
                operation_id = operation.get('operationId', f"{method}_{path.replace('/', '_')}")
                class_name = f"{operation_id.replace('_', ' ').title().replace(' ', '')}Test"
                
                print(f"  📝 Generating {class_name}...")
                
                test_prompt = f'''
Generate comprehensive RestAssured TestNG tests for:

Endpoint: {method.upper()} {path}
Operation ID: {operation_id}
Summary: {operation.get('summary', '')}
Parameters: {json.dumps(operation.get('parameters', []), indent=2)}
Request Body: {json.dumps(operation.get('requestBody', {}), indent=2)}
Responses: {json.dumps(operation.get('responses', {}), indent=2)}

Base URL: {base_url}

Generate a complete test class named {class_name} that extends BaseApiTest with:
1. @Test methods for success scenarios
2. @Test methods for error scenarios  
3. Data providers for different test cases
4. Proper assertions for status codes and response body
5. JSON schema validation where applicable
6. Resource cleanup after tests

Package: com.example.api.tests
Include all necessary imports and TestNG annotations.
'''
                
                try:
                    test_code = llm_client.generate(test_prompt, max_tokens=3000)
                    filename = f"src/test/java/com/example/api/tests/{class_name}.java"
                    with open(filename, "w") as f:
                        f.write(test_code)
                    print(f"    ✅ Generated {class_name}.java")
                except Exception as e:
                    print(f"    ❌ Error generating {class_name}: {e}")
    
    # Generate TestNG suite XML
    print("📋 Generating TestNG suite XML...")
    suite_xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<suite name="API Test Suite" parallel="methods" thread-count="5">
    <parameter name="baseUrl" value="{base_url}"/>
    
    <test name="API Tests">
        <classes>
            <class name="com.example.api.tests.BaseApiTest"/>
'''
    
    # Add all generated test classes
    java_files = Path("src/test/java/com/example/api/tests").glob("*Test.java")
    for java_file in java_files:
        if java_file.name != "BaseApiTest.java":
            class_name = java_file.stem
            suite_xml += f'            <class name="com.example.api.tests.{class_name}"/>\n'
    
    suite_xml += '''        </classes>
    </test>
</suite>'''
    
    with open("src/main/resources/testng.xml", "w") as f:
        f.write(suite_xml)
    
    # Create run script
    print("🚀 Creating run script...")
    run_script = f'''#!/bin/bash
echo "🧪 Running API Tests..."
echo "Base URL: {base_url}"
echo "=========================="

# Set API token (replace with your actual token)
export API_TOKEN="your-api-token-here"

# Run tests
mvn clean test -DbaseUrl="{base_url}" -DapiToken="$API_TOKEN"

echo "📊 Test execution completed!"
echo "Check target/surefire-reports/ for detailed results"
'''
    
    with open("run-tests.sh", "w") as f:
        f.write(run_script)
    
    os.chmod("run-tests.sh", 0o755)  # Make executable
    
    # Create Windows batch script
    run_batch = f'''@echo off
echo 🧪 Running API Tests...
echo Base URL: {base_url}
echo ==========================

REM Set API token (replace with your actual token)
set API_TOKEN=your-api-token-here

REM Run tests
mvn clean test -DbaseUrl="{base_url}" -DapiToken=%API_TOKEN%

echo 📊 Test execution completed!
echo Check target/surefire-reports/ for detailed results
pause
'''
    
    with open("run-tests.bat", "w") as f:
        f.write(run_batch)
    
    print("\n🎉 Setup completed successfully!")
    print("=" * 60)
    print(f"Generated {test_count} test classes")
    print(f"Project structure created in: {os.getcwd()}")
    print()
    print("📋 Next steps:")
    print("1. Set your API token in run-tests.sh or run-tests.bat")
    print("2. Run: ./run-tests.sh (Linux/Mac) or run-tests.bat (Windows)")
    print("3. Or run manually: mvn clean test")
    print("4. Check results in target/surefire-reports/")
    print()
    print("🔧 To customize:")
    print("- Edit BaseApiTest.java for authentication setup")
    print("- Modify TestDataFactory.java for specific test data")
    print("- Update individual test classes as needed")

if __name__ == "__main__":
    quick_setup()
