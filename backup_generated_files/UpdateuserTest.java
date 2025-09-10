package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

/**
 * Generated test class for PUT /user/{username}
 * Based on Swagger/OpenAPI specification
 */
public class UpdateuserTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testUpdateuserSuccess() {
        given()
            .contentType(ContentType.JSON)
            .body(testDataFactory.createValidUser().toString())
        .when()
            .put("/user/testuser")
        .then()
            .statusCode(anyOf(equalTo(200)));
    }

    @Test
    public void testUpdateuserBadRequest() {
        given()
            .contentType(ContentType.JSON)
            .body("{}")  // Empty/invalid body
        .when()
            .put("/user/testuser")
        .then()
            .statusCode(400);
    }

    @Test
    public void testUpdateuserNotFound() {
        given()
            .contentType(ContentType.JSON)
            .body(testDataFactory.createValidUser().toString())
        .when()
            .put("/user/nonexistentuser")
        .then()
            .statusCode(404);
    }

    @Test
    public void testUpdateuserMethodNotAllowed() {
        given()
        .when()
            .get("/user/testuser")
        .then()
            .statusCode(405);
    }
}
