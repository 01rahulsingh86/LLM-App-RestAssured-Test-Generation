package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import io.restassured.specification.RequestSpecification;
import org.testng.annotations.*;
import java.util.*;

public class BaseApiTest {
    
    protected static final String BASE_URL = System.getProperty("baseUrl", "https://petstore.swagger.io/v2");
    protected static final String API_TOKEN = System.getProperty("apiToken", "demo-token");
    
    @BeforeSuite
    public void globalSetup() {
        RestAssured.baseURI = BASE_URL;
        RestAssured.enableLoggingOfRequestAndResponseIfValidationFails();
        System.out.println("API Test Suite Started - Base URL: " + BASE_URL);
    }
    
    @AfterSuite
    public void globalTeardown() {
        System.out.println("API Test Suite Completed");
    }
    
    protected RequestSpecification getAuthenticatedRequest() {
        return RestAssured.given()
            .contentType(ContentType.JSON)
            .accept(ContentType.JSON)
            .header("api_key", API_TOKEN);
    }
}