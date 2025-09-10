package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

/**
 * Generated test class for GET /user/{username}
 * Based on Swagger/OpenAPI specification
 */
public class GetuserbynameTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testGetuserbynameSuccess() {
        given()
        .when()
            .get("/user/testuser")
        .then()
            .statusCode(anyOf(equalTo(200)));
    }

    @Test
    public void testGetuserbynameBadRequest() {
        given()
        .when()
            .get("/user/testuser")
        .then()
            .statusCode(400);
    }

    @Test
    public void testGetuserbynameNotFound() {
        given()
        .when()
            .get("/user/nonexistentuser")
        .then()
            .statusCode(404);
    }

    @Test
    public void testGetuserbynameMethodNotAllowed() {
        given()
        .when()
            .post("/user/testuser")
        .then()
            .statusCode(405);
    }
}
