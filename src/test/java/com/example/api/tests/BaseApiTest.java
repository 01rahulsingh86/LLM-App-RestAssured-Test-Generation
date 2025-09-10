package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import io.restassured.specification.RequestSpecification;
import org.testng.annotations.*;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

public class BaseApiTest {
    
    protected static final String BASE_URL = System.getProperty("baseUrl", "https://petstore.swagger.io/v2");
    protected static final String API_TOKEN = System.getProperty("apiToken", "demo-token");
    
    // Resource tracking for cleanup
    private static final Map<String, List<Object>> resourcesToCleanup = new ConcurrentHashMap<>();
    
    @BeforeSuite
    public void globalSetup() {
        RestAssured.baseURI = BASE_URL;
        RestAssured.enableLoggingOfRequestAndResponseIfValidationFails();
        System.out.println("🧪 API Test Suite Started - Base URL: " + BASE_URL);
    }
    
    @AfterSuite
    public void globalTeardown() {
        performGlobalCleanup();
        System.out.println("✅ API Test Suite Completed");
    }
    
    protected RequestSpecification getAuthenticatedRequest() {
        return RestAssured.given()
            .contentType(ContentType.JSON)
            .accept(ContentType.JSON)
            .header("api_key", API_TOKEN);
    }
    
    protected void addResourceForCleanup(String resourceType, Object resourceId) {
        resourcesToCleanup.computeIfAbsent(resourceType, k -> new ArrayList<>()).add(resourceId);
    }
    
    private void performGlobalCleanup() {
        // Cleanup logic for created resources
        resourcesToCleanup.clear();
    }
}