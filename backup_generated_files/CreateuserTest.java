package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

/**
 * Generated test class for POST /user
 * Based on Swagger/OpenAPI specification
 */
public class CreateuserTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testCreateuserSuccess() {
        given()
            .contentType(ContentType.JSON)
            .body(testDataFactory.createValidUser().toString())
        .when()
            .post("/user")
        .then()
            .statusCode(anyOf(equalTo(200)));
    }

    @Test
    public void testCreateuserMethodNotAllowed() {
        given()
        .when()
            .get("/user")
        .then()
            .statusCode(405);
    }
}
