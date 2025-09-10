#!/usr/bin/env python3
"""
Generic Swagger/OpenAPI Test Generator
Parses Swagger documentation and generates accurate API tests based on the specification
"""

import json
import yaml
import requests
from pathlib import Path
from urllib.parse import urlparse
import re

class SwaggerTestGenerator:
    def __init__(self, swagger_url_or_file, output_dir="src/test/java/com/example/api/tests"):
        self.swagger_spec = self._load_swagger_spec(swagger_url_or_file)
        self.output_dir = Path(output_dir)
        self.base_package = "com.example.api.tests"
        self.schemas = self.swagger_spec.get('definitions', {}) or self.swagger_spec.get('components', {}).get('schemas', {})
        
    def _load_swagger_spec(self, source):
        """Load Swagger spec from URL or file"""
        if source.startswith('http'):
            response = requests.get(source)
            response.raise_for_status()
            try:
                return response.json()
            except json.JSONDecodeError:
                return yaml.safe_load(response.text)
        else:
            with open(source, 'r') as f:
                content = f.read()
                try:
                    return json.loads(content)
                except json.JSONDecodeError:
                    return yaml.safe_load(content)
    
    def _get_base_url(self):
        """Extract base URL from Swagger spec"""
        if 'servers' in self.swagger_spec:
            return self.swagger_spec['servers'][0]['url']
        elif 'host' in self.swagger_spec:
            scheme = self.swagger_spec.get('schemes', ['https'])[0]
            base_path = self.swagger_spec.get('basePath', '')
            return f"{scheme}://{self.swagger_spec['host']}{base_path}"
        return "http://localhost:8080"
    
    def _extract_path_params(self, path):
        """Extract path parameters from endpoint path"""
        return re.findall(r'\{([^}]+)\}', path)
    
    def _get_success_status_codes(self, responses):
        """Get success status codes from responses"""
        success_codes = []
        for code, response_def in responses.items():
            if isinstance(code, str) and code.isdigit():
                code_int = int(code)
                if 200 <= code_int < 300:
                    success_codes.append(code_int)
            elif code == 'default':
                success_codes.append(200)
        return success_codes or [200]
    
    def _get_error_status_codes(self, responses):
        """Get error status codes from responses"""
        error_codes = {}
        for code, response_def in responses.items():
            if isinstance(code, str) and code.isdigit():
                code_int = int(code)
                if code_int >= 400:
                    description = response_def.get('description', '')
                    error_codes[code_int] = description
        return error_codes
    
    def _generate_test_data_for_schema(self, schema_name, schema_def):
        """Generate test data based on schema definition"""
        if not schema_def or 'properties' not in schema_def:
            return "{}"
        
        properties = schema_def['properties']
        required_fields = schema_def.get('required', [])
        
        # Generate valid object
        valid_obj = {}
        for prop, prop_def in properties.items():
            prop_type = prop_def.get('type', 'string')
            if prop_type == 'string':
                if 'enum' in prop_def:
                    valid_obj[prop] = prop_def['enum'][0]
                elif prop == 'email':
                    valid_obj[prop] = "test@example.com"
                elif prop in ['status', 'userStatus']:
                    valid_obj[prop] = "available"
                else:
                    valid_obj[prop] = f"test_{prop}"
            elif prop_type == 'integer':
                valid_obj[prop] = 1
            elif prop_type == 'boolean':
                valid_obj[prop] = True
            elif prop_type == 'array':
                valid_obj[prop] = ["item1"]
            elif prop_type == 'object':
                valid_obj[prop] = {"id": 1}
        
        return json.dumps(valid_obj, indent=2)
    
    def _generate_request_body_tests(self, operation_spec, method):
        """Generate request body test cases"""
        tests = []
        
        # Check for request body in OpenAPI 3.0 format
        request_body = operation_spec.get('requestBody')
        if request_body:
            content = request_body.get('content', {})
            if 'application/json' in content:
                schema = content['application/json'].get('schema', {})
                schema_ref = schema.get('$ref')
                
                if schema_ref:
                    schema_name = schema_ref.split('/')[-1]
                    if schema_name in self.schemas:
                        test_data = self._generate_test_data_for_schema(schema_name, self.schemas[schema_name])
                        return f'testDataFactory.createValid{schema_name}().toString()'
        
        # Check for parameters in Swagger 2.0 format
        parameters = operation_spec.get('parameters', [])
        body_param = None
        for param in parameters:
            if param.get('in') == 'body':
                body_param = param
                break
        
        if body_param and 'schema' in body_param:
            schema = body_param['schema']
            schema_ref = schema.get('$ref')
            if schema_ref:
                schema_name = schema_ref.split('/')[-1]
                return f'testDataFactory.createValid{schema_name}().toString()'
        
        return '"{}"'  # Default empty JSON
    
    def _generate_path_param_values(self, path_params, test_type="valid"):
        """Generate path parameter values for testing"""
        values = {}
        for param in path_params:
            if test_type == "valid":
                if 'id' in param.lower():
                    values[param] = "1"
                elif 'name' in param.lower():
                    values[param] = "testuser"
                else:
                    values[param] = "test_value"
            else:  # invalid/not_found
                if 'id' in param.lower():
                    values[param] = "999999"
                elif 'name' in param.lower():
                    values[param] = "nonexistentuser"
                else:
                    values[param] = "nonexistent"
        return values
    
    def _generate_query_params(self, operation_spec):
        """Generate query parameter tests"""
        parameters = operation_spec.get('parameters', [])
        query_params = [p for p in parameters if p.get('in') == 'query']
        
        if not query_params:
            return "", ""
        
        valid_params = []
        invalid_params = []
        
        for param in query_params:
            param_name = param['name']
            param_type = param.get('type', 'string')
            
            if param_type == 'string':
                if 'enum' in param:
                    valid_params.append(f'.queryParam("{param_name}", "{param["enum"][0]}")')
                    invalid_params.append(f'.queryParam("{param_name}", "invalid_value")')
                else:
                    valid_params.append(f'.queryParam("{param_name}", "test_value")')
                    invalid_params.append(f'.queryParam("{param_name}", "")')
            elif param_type == 'integer':
                valid_params.append(f'.queryParam("{param_name}", 1)')
                invalid_params.append(f'.queryParam("{param_name}", -1)')
        
        return '\n            '.join(valid_params), '\n            '.join(invalid_params)
    
    def _generate_test_class(self, class_name, endpoint, method, operation_spec):
        """Generate a complete test class for an endpoint"""
        
        path_params = self._extract_path_params(endpoint)
        success_codes = self._get_success_status_codes(operation_spec.get('responses', {}))
        error_codes = self._get_error_status_codes(operation_spec.get('responses', {}))
        
        valid_query_params, invalid_query_params = self._generate_query_params(operation_spec)
        
        # Generate path parameter replacements
        valid_path_values = self._generate_path_param_values(path_params, "valid")
        invalid_path_values = self._generate_path_param_values(path_params, "invalid")
        
        test_endpoint = endpoint
        invalid_endpoint = endpoint
        for param, value in valid_path_values.items():
            test_endpoint = test_endpoint.replace(f'{{{param}}}', value)
        for param, value in invalid_path_values.items():
            invalid_endpoint = invalid_endpoint.replace(f'{{{param}}}', value)
        
        method_lower = method.lower()
        
        # Start building the test class
        class_content = f'''package {self.base_package};

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

/**
 * Generated test class for {method.upper()} {endpoint}
 * Based on Swagger/OpenAPI specification
 */
public class {class_name} extends BaseApiTest {{
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
'''
        
        # Success test
        success_codes_str = ', '.join([f'equalTo({code})' for code in success_codes])
        
        class_content += f'''    @Test
    public void test{class_name.replace("Test", "")}Success() {{
        given()'''
        
        # Add request body for POST/PUT methods
        if method.upper() in ['POST', 'PUT']:
            request_body = self._generate_request_body_tests(operation_spec, method)
            class_content += f'''
            .contentType(ContentType.JSON)
            .body({request_body})'''
        
        # Add query parameters
        if valid_query_params:
            class_content += f'''
            {valid_query_params}'''
        
        class_content += f'''
        .when()
            .{method_lower}("{test_endpoint}")
        .then()
            .statusCode(anyOf({success_codes_str}));
    }}
'''
        
        # Bad request test (400)
        if 400 in error_codes:
            class_content += f'''
    @Test
    public void test{class_name.replace("Test", "")}BadRequest() {{
        given()'''
            
            if method.upper() in ['POST', 'PUT']:
                class_content += '''
            .contentType(ContentType.JSON)
            .body("{}")  // Empty/invalid body'''
            
            if invalid_query_params:
                class_content += f'''
            {invalid_query_params}'''
            
            class_content += f'''
        .when()
            .{method_lower}("{test_endpoint}")
        .then()
            .statusCode(400);
    }}
'''
        
        # Not found test (404)
        if 404 in error_codes and path_params:
            class_content += f'''
    @Test
    public void test{class_name.replace("Test", "")}NotFound() {{
        given()'''
            
            if method.upper() in ['POST', 'PUT']:
                request_body = self._generate_request_body_tests(operation_spec, method)
                class_content += f'''
            .contentType(ContentType.JSON)
            .body({request_body})'''
            
            class_content += f'''
        .when()
            .{method_lower}("{invalid_endpoint}")
        .then()
            .statusCode(404);
    }}
'''
        
        # Method not allowed test (405)
        wrong_method = 'get' if method.lower() != 'get' else 'post'
        class_content += f'''
    @Test
    public void test{class_name.replace("Test", "")}MethodNotAllowed() {{
        given()
        .when()
            .{wrong_method}("{test_endpoint}")
        .then()
            .statusCode(405);
    }}
'''
        
        # Add other error code tests
        for error_code, description in error_codes.items():
            if error_code not in [400, 404, 405]:
                test_name = description.replace(' ', '').replace('-', '')
                class_content += f'''
    @Test
    public void test{class_name.replace("Test", "")}{test_name}() {{
        // Test for {error_code}: {description}
        given()
        .when()
            .{method_lower}("{test_endpoint}")
        .then()
            .statusCode({error_code});
    }}
'''
        
        class_content += "}\n"
        return class_content
    
    def _create_base_classes(self):
        """Create BaseApiTest and TestDataFactory classes"""
        
        # BaseApiTest
        base_test_content = f'''package {self.base_package};

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import io.restassured.specification.RequestSpecification;
import org.testng.annotations.*;
import java.util.*;

public class BaseApiTest {{
    
    protected static final String BASE_URL = System.getProperty("baseUrl", "{self._get_base_url()}");
    protected static final String API_TOKEN = System.getProperty("apiToken", "demo-token");
    
    @BeforeSuite
    public void globalSetup() {{
        RestAssured.baseURI = BASE_URL;
        RestAssured.enableLoggingOfRequestAndResponseIfValidationFails();
        System.out.println("API Test Suite Started - Base URL: " + BASE_URL);
    }}
    
    @AfterSuite
    public void globalTeardown() {{
        System.out.println("API Test Suite Completed");
    }}
    
    protected RequestSpecification getAuthenticatedRequest() {{
        return RestAssured.given()
            .contentType(ContentType.JSON)
            .accept(ContentType.JSON)
            .header("api_key", API_TOKEN);
    }}
}}'''
        
        # TestDataFactory with schema-based methods
        factory_content = f'''package {self.base_package};

import com.github.javafaker.Faker;
import org.json.JSONObject;
import org.json.JSONArray;
import java.util.Random;

public class TestDataFactory {{
    
    private final Faker faker;
    private final Random random;
    
    public TestDataFactory() {{
        this.faker = new Faker();
        this.random = new Random();
    }}
    
'''
        
        # Generate factory methods for each schema
        for schema_name, schema_def in self.schemas.items():
            test_data = self._generate_test_data_for_schema(schema_name, schema_def)
            factory_content += f'''    public JSONObject createValid{schema_name}() {{
        return new JSONObject({test_data});
    }}
    
'''
        
        factory_content += "}\n"
        
        return base_test_content, factory_content
    
    def generate_all_tests(self):
        """Generate all test files based on Swagger specification"""
        
        # Create output directory
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Clean existing files
        for java_file in self.output_dir.glob("*.java"):
            java_file.unlink()
        
        print(f"Generating tests from Swagger specification...")
        print(f"API Title: {self.swagger_spec.get('info', {}).get('title', 'Unknown API')}")
        print(f"API Version: {self.swagger_spec.get('info', {}).get('version', 'Unknown')}")
        print(f"Base URL: {self._get_base_url()}")
        
        # Create base classes
        base_test_content, factory_content = self._create_base_classes()
        
        with open(self.output_dir / "BaseApiTest.java", 'w') as f:
            f.write(base_test_content)
        print("  Created BaseApiTest.java")
        
        with open(self.output_dir / "TestDataFactory.java", 'w') as f:
            f.write(factory_content)
        print("  Created TestDataFactory.java")
        
        # Generate test classes for each endpoint
        paths = self.swagger_spec.get('paths', {})
        test_count = 0
        
        for endpoint, path_spec in paths.items():
            for method, operation_spec in path_spec.items():
                if method.upper() in ['GET', 'POST', 'PUT', 'DELETE', 'PATCH']:
                    
                    # Generate class name from operation ID or endpoint
                    operation_id = operation_spec.get('operationId', '')
                    if operation_id:
                        class_name = ''.join(word.capitalize() for word in operation_id.split('_')) + 'Test'
                    else:
                        # Generate from endpoint and method
                        path_parts = [part.capitalize() for part in endpoint.split('/') if part and not part.startswith('{')]
                        method_name = method.capitalize()
                        class_name = method_name + ''.join(path_parts) + 'Test'
                    
                    # Generate the test class
                    test_content = self._generate_test_class(class_name, endpoint, method, operation_spec)
                    
                    # Write to file
                    with open(self.output_dir / f"{class_name}.java", 'w') as f:
                        f.write(test_content)
                    
                    print(f"  Created {class_name}.java for {method.upper()} {endpoint}")
                    test_count += 1
        
        print(f"\nGenerated {test_count} test classes based on Swagger specification")
        print("Tests include proper status code validation based on documented responses")

def main():
    """Main function to run the generator"""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python swagger_test_generator.py <swagger_url_or_file> [output_dir]")
        print("Example: python swagger_test_generator.py https://petstore.swagger.io/v2/swagger.json")
        sys.exit(1)
    
    swagger_source = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "src/test/java/com/example/api/tests"
    
    try:
        generator = SwaggerTestGenerator(swagger_source, output_dir)
        generator.generate_all_tests()
        print("\nSuccess! Run 'mvn clean test' to execute the generated tests.")
        
    except Exception as e:
        print(f"Error generating tests: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
